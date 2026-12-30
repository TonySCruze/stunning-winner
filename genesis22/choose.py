"""Lock the candidate from development outcomes only."""
from pathlib import Path
import sys

from autoresearch.runner import digest, read, save
from .model import TRAIN
from .prepare import curriculum_records, meta
from .rooms import training_examples


def choose(root: Path) -> dict:
    current_meta = meta()
    if current_meta != read(root / "meta.json"):
        raise ValueError("GENESIS-22 study inputs changed")
    baseline = read(root / "baseline-dev.json")
    training = read(root / "training.json")
    example_path = root / "training-examples.json"
    if read(example_path) != curriculum_records():
        raise ValueError("GENESIS-22 recorded training examples differ from the frozen curriculum")
    if set(training) != set(TRAIN):
        raise ValueError("GENESIS-22 training arm roster mismatch")
    hashes = {}
    ranking = []
    for arm in TRAIN:
        result = training[arm]
        if len(result["history"]) != len(training_examples()) or result["exposures"] != 63:
            raise ValueError(f"Unexpected training exposure count for {arm}")
        checkpoint = root / f"{arm}.pt"
        checkpoint_hash = digest(checkpoint)
        if checkpoint_hash != result["sha"]:
            raise ValueError(f"Checkpoint hash mismatch for {arm}")
        hashes[checkpoint.name] = checkpoint_hash
        dev = result["development"]
        ranking.append({
            "arm": arm,
            "completed": dev["completed"],
            "invalid_responses": dev["invalid_responses"],
            "repeated_rejected_actions": dev["repeated_rejected_actions"],
            "probe_actions_correct": dev["probe_actions_correct"],
            "probe_reports_correct": dev["probe_reports_correct"],
            "seconds": result["seconds"],
        })
    # Prefer completion, grounded reports, action accuracy, and fewer errors;
    # if otherwise equal, choose the single-frame arm for lower inference cost.
    ranking.sort(key=lambda row: (
        -row["completed"],
        -row["probe_reports_correct"],
        -row["probe_actions_correct"],
        row["invalid_responses"],
        row["repeated_rejected_actions"],
        row["seconds"],
        row["arm"] == "spatial-three-frame",
    ))
    return {
        **current_meta,
        "hashes": hashes,
        "training": digest(root / "training.json"),
        "training_examples": digest(example_path),
        "baseline_dev": digest(root / "baseline-dev.json"),
        "development_ranking": ranking,
        "selected_arm": ranking[0]["arm"],
        "lineage_base_dev": {
            "completed": baseline["development"]["completed"],
            "invalid_responses": baseline["development"]["invalid_responses"],
            "probe_actions_correct": baseline["development"]["probe_actions_correct"],
            "probe_reports_correct": baseline["development"]["probe_reports_correct"],
        },
    }


if __name__ == "__main__":
    save(Path(sys.argv[2]), choose(Path(sys.argv[1])))
