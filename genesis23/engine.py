"""Baseline-only spatial assessment of the GENESIS-21 visual lineage."""
from pathlib import Path
from time import perf_counter

from autoresearch.runner import digest, read, report_progress, save
from genesis11.usage import peak_bytes
from genesis21.model import load as load_parent, runtime_info
from genesis22.engine import probe, rollout
from genesis22.model import release
from . import study_id
from .prepare import PARENT, selected_device
from .rooms import (
    DEV_ROLLOUT_SEEDS,
    PROTECTED_ROLLOUT_SEEDS,
    development_probes,
    protected_probes,
)

ARM = "spatial-three-frame"
RAM_LIMIT = int(10.5 * 1024 ** 3)
GPU_MEMORY_LIMIT = int(13 * 1024 ** 3)
STUDY_ID = study_id()


def memory(model=None) -> int:
    used = peak_bytes()
    if used > RAM_LIMIT:
        raise MemoryError(f"Peak working set {used} exceeds {RAM_LIMIT}")
    if model is not None:
        runtime = runtime_info(model)
        if runtime["peak_device_reserved_bytes"] > GPU_MEMORY_LIMIT:
            raise MemoryError(
                "Peak accelerator memory "
                f"{runtime['peak_device_reserved_bytes']} exceeds {GPU_MEMORY_LIMIT}"
            )
    return used


def _load():
    model, tok, size = load_parent(
        "08-lineage-base",
        PARENT,
        device=str(selected_device()),
    )
    memory(model)
    return model, tok, size


def evaluate_split(model, tok, split: str) -> dict:
    if split == "dev":
        probes = development_probes()
        seeds = DEV_ROLLOUT_SEEDS
    elif split == "protected":
        probes = protected_probes()
        seeds = PROTECTED_ROLLOUT_SEEDS
    else:
        raise ValueError(f"Unknown {STUDY_ID} split: {split}")

    def progress(event, **details):
        report_progress(event, study=STUDY_ID, **details)

    started = perf_counter()
    runtime = runtime_info(model)
    report_progress(
        "evaluation_started",
        study=STUDY_ID,
        split=split,
        arm=ARM,
        device=runtime["device"],
        accelerator=runtime["accelerator"],
        rollouts=len(seeds),
        probes=len(probes),
    )
    cache = {}
    probe_rows = [
        probe(model, tok, row, ARM, cache, progress=progress)
        for row in probes
    ]
    episodes = [
        rollout(model, tok, seed, split, ARM, progress=progress)
        for seed in seeds
    ]
    runtime = runtime_info(model)
    return {
        "arm": ARM,
        "split": split,
        "probes": probe_rows,
        "episodes": episodes,
        "completed": sum(row["completed"] for row in episodes),
        "invalid_responses": sum(row["invalid_responses"] for row in episodes),
        "repeated_rejected_actions": sum(
            row["repeated_rejected_actions"] for row in episodes
        ),
        "probe_actions_correct": sum(row["action_correct"] for row in probe_rows),
        "probe_reports_correct": sum(row["report_correct"] for row in probe_rows),
        "seconds": perf_counter() - started,
        "peak_bytes": memory(model),
        "runtime": runtime,
    }


def develop(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    model, tok, size = _load()
    try:
        result = evaluate_split(model, tok, "dev")
        save(root / "baseline-dev.json", {"size": size, "development": result})
        report_progress(
            "development_baseline_saved",
            study=STUDY_ID,
            completed=result["completed"],
            total=len(result["episodes"]),
            reports_correct=result["probe_reports_correct"],
            reports_total=len(result["probes"]),
        )
    finally:
        del model, tok
        release()


def evaluate(root: Path) -> None:
    choices = read(Path("research") / f"{STUDY_ID}-choices.json")
    if digest(PARENT) != choices["parent"]:
        raise ValueError(f"{STUDY_ID} parent checkpoint hash changed")
    model, tok, size = _load()
    try:
        started = perf_counter()
        result = evaluate_split(model, tok, "protected")
        result["size"] = size
        result["parent_sha256"] = digest(PARENT)
        result["seconds"] = perf_counter() - started
        result["peak_bytes"] = memory(model)
        save(root / "test.json", {"spatial-parent": result})
        report_progress(
            "protected_baseline_saved",
            study=STUDY_ID,
            completed=result["completed"],
            total=len(result["episodes"]),
            reports_correct=result["probe_reports_correct"],
            reports_total=len(result["probes"]),
        )
    finally:
        del model, tok
        release()
