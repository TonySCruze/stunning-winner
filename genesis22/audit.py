from pathlib import Path
import sys

from autoresearch.runner import read
from .choose import choose
from .rooms import PROTECTED_SEEDS, TRAIN_SEEDS, training_examples
from .score import score_all

if __name__ == "__main__":
    root = Path(sys.argv[1])
    choices = read(Path("research/GENESIS-22-choices.json"))
    if choose(root) != choices:
        raise ValueError("GENESIS-22 development lock differs from recomputed choices")
    examples = training_examples()
    if any(row["seed"] not in TRAIN_SEEDS or row["split"] != "practice" for row in examples):
        raise ValueError("Protected or development data entered training")
    if set(TRAIN_SEEDS) & set(PROTECTED_SEEDS):
        raise ValueError("Training and protected seed rosters overlap")
    results = score_all(root)
    if results != read(Path(sys.argv[2])):
        raise ValueError("GENESIS-22 protected scores differ from archived evidence")
