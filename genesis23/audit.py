"""Audit GENESIS-23 baseline provenance, rosters and protected scores."""
from pathlib import Path
import sys

from autoresearch.runner import read
from .choose import choose
from .prepare import PARENT, STUDY_ID
from .rooms import (
    ALL_SEEDS,
    DEV_ROLLOUT_SEEDS,
    PROTECTED_ROLLOUT_SEEDS,
)
from .score import score_all

if __name__ == "__main__":
    root = Path(sys.argv[1])
    choices = read(Path("research") / f"{STUDY_ID}-choices.json")
    if choose(root) != choices:
        raise ValueError(f"{STUDY_ID} development lock differs from recomputed inputs")
    if len(ALL_SEEDS) != len(set(ALL_SEEDS)):
        raise ValueError(f"{STUDY_ID} seed rosters overlap")
    if set(DEV_ROLLOUT_SEEDS) & set(PROTECTED_ROLLOUT_SEEDS):
        raise ValueError("Development and protected rollout seeds overlap")
    results = score_all(root)
    archived = read(Path(sys.argv[2]))
    if results != archived:
        raise ValueError(f"{STUDY_ID} protected scores differ from archived evidence")
    if results["parent_sha256"] != choices["parent"]:
        raise ValueError(f"{STUDY_ID} spatial baseline parent changed")
    if not PARENT.is_file():
        raise FileNotFoundError(PARENT)
