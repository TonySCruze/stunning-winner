from pathlib import Path
import sys

from autoresearch.runner import read
from .choose import choose
from .rooms import (
    DEV_PROBE_SEEDS,
    DEV_SEEDS,
    PROTECTED_PROBE_SEEDS,
    PROTECTED_SEEDS,
    TRAIN_SEEDS,
    training_examples,
)
from .score import score_all


if __name__ == "__main__":
    root = Path(sys.argv[1])
    choices = read(Path("research/GENESIS-24-choices.json"))
    if choose(root) != choices:
        raise ValueError("GENESIS-24 development lock differs from recomputed choices")
    roster_sets = (
        set(TRAIN_SEEDS),
        set(DEV_SEEDS),
        set(DEV_PROBE_SEEDS),
        set(PROTECTED_SEEDS),
        set(PROTECTED_PROBE_SEEDS),
    )
    if any(left & right for i, left in enumerate(roster_sets) for right in roster_sets[i + 1:]):
        raise ValueError("GENESIS-24 data splits overlap")
    if any(
        row["split"] != "practice" or row["seed"] not in TRAIN_SEEDS
        for row in training_examples()
    ):
        raise ValueError("Non-practice data entered the GENESIS-24 training curriculum")
    if score_all(root) != read(Path(sys.argv[2])):
        raise ValueError("GENESIS-24 protected scores differ from the scored evidence")
