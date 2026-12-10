"""Compute development targets, then evaluate precommitted test choices."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import torch
from adaptation.fit import filehash
from .task import (ACTIONS, CFG, DEV, TEST, KINDS, STRESS, Episode, change,
                   features, parent, run_arm, trials)


def settings():
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)


def diagnostics(seed, source, kind):
    start = time.perf_counter()
    link, labels = change(seed, kind)
    data = trials(seed, labels)
    values = features(Episode(seed, source, link, "full"), data)
    return values, time.perf_counter()-start


def world(job):
    folder, seed, choices = job
    settings()
    source, digest, pretrain = parent(folder, seed)
    development = seed in DEV
    if development != (choices is None):
        raise ValueError("Invalid cohort")
    for kind in KINDS if development else (*KINDS, STRESS):
        path = folder / f"{seed}-{kind}.json"
        identity = dict(seed=seed, kind=kind, parent=digest, config=CFG,
                        task=filehash(Path(__file__).with_name("task.py")))
        if path.exists():
            if json.loads(path.read_text())["identity"] != identity:
                raise ValueError("Existing record from a different study")
            continue
        values, elapsed = diagnostics(seed, source, kind)
        order = list(ACTIONS)
        if not development:
            decision = choices[f"{seed}-{kind}"]
            if decision["features"] != values or decision["parent"] != digest:
                raise ValueError("Precommit mismatch")
            picked = decision["action"]
            order = [picked] + [a for a in ACTIONS if a != picked]
        link, labels = change(seed, kind)
        batches = trials(seed, labels)
        record = dict(identity=identity, features=values, probe_seconds=elapsed,
                      pretrain_seconds=pretrain, results={})
        for arm in order:
            try:
                record["results"][arm] = run_arm(seed, source, link, labels, arm, batches)
            except Exception as exc:
                with (folder/f"{seed}-errors.jsonl").open("a") as f:
                    f.write(json.dumps([kind, arm, repr(exc)])+"\n")
                raise
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(record, allow_nan=False))
        tmp.replace(path)
    return seed


def records(folder, development):
    result = []
    for seed in DEV if development else TEST:
        for kind in KINDS if development else (*KINDS, STRESS):
            row = json.loads((folder/f"{seed}-{kind}.json").read_text())
            meta = row["identity"]
            if (meta["seed"], meta["kind"], meta["config"]) != (seed, kind, CFG):
                raise ValueError("Record mismatch")
            if meta["task"] != filehash(Path(__file__).with_name("task.py")):
                raise ValueError("Source mismatch")
            if set(row["results"]) != set(ACTIONS):
                raise ValueError("Missing result")
            result.append(row)
    return result


def main(folder, stage):
    if stage not in ("dev", "test"):
        raise ValueError(stage)
    folder.mkdir(exist_ok=True, parents=True)
    choices = None
    if stage == "test":
        choices = json.loads(Path("research/H4-P02-choices.json").read_text())["choices"]
    with ProcessPoolExecutor(max_workers=2) as pool:
        for seed in pool.map(world, [(folder, s, choices) for s in (DEV if stage=="dev" else TEST)]):
            print("Finished", stage, seed, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2])
