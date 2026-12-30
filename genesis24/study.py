from pathlib import Path
import os
import sys

from autoresearch.runner import read
from .prepare import meta, verify_models


if __name__ == "__main__":
    root, phase = Path(sys.argv[1]), sys.argv[2]
    marker = os.environ.get("EVOMIND_P06_BUDGET_LOCK")
    if not marker or not Path(marker).is_file() or Path(marker).name != "GENESIS-24-budget.lock":
        raise ValueError("Run GENESIS-24 through AutoResearch")
    verify_models()
    if meta() != read(root / "meta.json"):
        raise ValueError("GENESIS-24 inputs changed")
    from .engine import develop, evaluate

    device = os.environ.get("EVOMIND_DEVICE", "cuda")
    if phase == "dev":
        develop(root, device=device)
    elif phase == "test":
        evaluate(root, device=device)
    else:
        raise ValueError(phase)
