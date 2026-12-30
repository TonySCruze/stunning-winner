"""AutoResearch study-phase dispatcher for the GENESIS-23 baseline."""
from pathlib import Path
import os
import sys

from autoresearch.runner import read
from . import study_id
from .prepare import meta, verify_models

if __name__ == "__main__":
    root, phase = Path(sys.argv[1]), sys.argv[2]
    current_study = study_id()
    marker = os.environ.get("EVOMIND_P06_BUDGET_LOCK")
    if (
        not marker
        or not Path(marker).is_file()
        or Path(marker).name != "GENESIS-23-budget.lock"
    ):
        raise ValueError(f"Run {current_study} through AutoResearch")
    if meta() != read(root / "meta.json"):
        raise ValueError(f"{current_study} inputs changed")
    from .engine import develop, evaluate
    if phase == "dev":
        develop(root)
    elif phase == "test":
        verify_models()
        evaluate(root)
    else:
        raise ValueError(phase)
