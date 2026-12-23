from pathlib import Path
import sys,os
from autoresearch.runner import read
from .prepare import meta

if __name__=="__main__":
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=="verify":
        from .score import score_all
        assert score_all(root)==read(Path("research/GENESIS-15.json"))
    else:
        marker=os.environ.get("EVOMIND_P06_BUDGET_LOCK")
        if not marker or not Path(marker).is_file() or Path(marker).name!="GENESIS-15-budget.lock":
            raise ValueError("Run through AutoResearch")
        assert meta()==read(root/"meta.json")
        from .engine import develop,evaluate
        if phase=="dev":
            develop(root)
        elif phase=="test":
            evaluate(root)
        else:
            raise ValueError(phase)
