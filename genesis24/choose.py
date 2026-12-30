from pathlib import Path
import sys

from autoresearch.runner import digest, read, save
from .prepare import curriculum_records, meta
from .rooms import training_examples


def choose(root: Path) -> dict:
    current_meta = meta()
    if current_meta != read(root / "meta.json"):
        raise ValueError("GENESIS-24 study inputs changed")
    if read(root / "training-examples.json") != curriculum_records():
        raise ValueError("Recorded GENESIS-24 practice examples differ from the frozen curriculum")
    baseline = read(root / "baseline-dev.json")
    if set(baseline["arms"]) != {"research-baseline", "genesis21-parent"}:
        raise ValueError("GENESIS-24 baseline development arm roster mismatch")
    training = read(root / "training.json")
    if set(training) != {"search-trained"}:
        raise ValueError("GENESIS-24 training arm roster mismatch")
    result = training["search-trained"]
    if result["updates"] != 32 or result["exposures"] != 63 or len(result["history"]) != 32:
        raise ValueError("GENESIS-24 training exposure count mismatch")
    checkpoint = root / "search-trained.pt"
    checkpoint_hash = digest(checkpoint)
    if checkpoint_hash != result["sha"]:
        raise ValueError("GENESIS-24 trained checkpoint hash mismatch")
    return {
        **current_meta,
        "hashes": {checkpoint.name: checkpoint_hash},
        "training": digest(root / "training.json"),
        "training_examples": digest(root / "training-examples.json"),
        "baseline_dev": digest(root / "baseline-dev.json"),
        "selected_arm": "search-trained",
        "development": {
            "research_baseline": baseline["arms"]["research-baseline"]["development"],
            "genesis21_parent": baseline["arms"]["genesis21-parent"]["development"],
            "candidate": result["development"],
            "retention_research_baseline": baseline["arms"]["research-baseline"]["retention_dev"]["summary"],
            "retention_genesis21_parent": baseline["arms"]["genesis21-parent"]["retention_dev"]["summary"],
            "retention_candidate": result["retention_dev"]["summary"],
        },
    }


if __name__ == "__main__":
    save(Path(sys.argv[2]), choose(Path(sys.argv[1])))
