from pathlib import Path
import os,sys
from autoresearch.runner import read,save
from .prepare import meta

if __name__=="__main__":
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=="verify":
        from .score import score_all
        assert score_all(root)==read(Path("research/GENESIS-19R4.json"))
    else:
        marker=os.environ.get("EVOMIND_P06_BUDGET_LOCK")
        if not marker or not Path(marker).is_file() or Path(marker).name!="GENESIS-19R4-budget.lock":
            raise ValueError("Run through AutoResearch")
        assert meta()==read(root/"meta.json")
        if phase=="dev":
            save(root/"dev.json",meta())
        elif phase=="test":
            from .engine import evaluate
            evaluate(root)
        else:
            raise ValueError(phase)
