"""AutoResearch study-phase dispatcher for the GENESIS-23 baseline."""
from pathlib import Path
import os
import sys

from autoresearch.runner import read
from .prepare import meta, verify_models

if __name__ == "__main__":
    root, phase = Path(sys.argv[1]), sys.argv[2]
    marker = os.environ.get("EVOMIND_P06_BUDGET_LOCK")
    if (
        not marker
        or not Path(marker).is_file()
        or Path(marker).name != "GENESIS-23-budget.lock"
    ):
        raise ValueError("Run through AutoResearch")
    if meta() != read(root / "meta.json"):
        raise ValueError("GENESIS-23 inputs changed")
    from .engine import develop, evaluate
    if phase == "dev":
        develop(root)
    elif phase == "test":
        verify_models()
        evaluate(root)
    else:
        raise ValueError(phase)
