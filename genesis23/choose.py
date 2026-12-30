"""Freeze the GENESIS-21 visual parent before the protected baseline run."""
from pathlib import Path
import sys

from autoresearch.runner import digest, read, save
from .prepare import STUDY_ID, meta
from .rooms import DEV_ROLLOUT_SEEDS, PROTECTED_ROLLOUT_SEEDS


def choose(root: Path) -> dict:
    current = meta()
    if current != read(root / "meta.json"):
        raise ValueError(f"{STUDY_ID} inputs changed")
    development = read(root / "baseline-dev.json")
    result = development["development"]
    if result["split"] != "dev":
        raise ValueError(f"{STUDY_ID} development split mismatch")
    if [row["seed"] for row in result["episodes"]] != list(DEV_ROLLOUT_SEEDS):
        raise ValueError(f"{STUDY_ID} development rollout roster mismatch")
    return {
        **current,
        "study": STUDY_ID,
        "development": digest(root / "baseline-dev.json"),
        "development_completed": result["completed"],
        "development_probe_actions_correct": result["probe_actions_correct"],
        "development_probe_reports_correct": result["probe_reports_correct"],
        "development_rollout_seeds": list(DEV_ROLLOUT_SEEDS),
        "protected_rollout_seeds": list(PROTECTED_ROLLOUT_SEEDS),
        "decision": "Measure the unchanged GENESIS-21 visual-trained parent; no checkpoint selection or promotion.",
    }


if __name__ == "__main__":
    save(Path(sys.argv[2]), choose(Path(sys.argv[1])))
