from .engine import development,evaluation
from .prepare import meta
from pathlib import Path
import os,sys


def main():
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=="verify":
        from .score import score_all
        from autoresearch.runner import read
        assert score_all(root)==read(Path("research/GENESIS-11.json"))
        return
    marker=os.environ.get("EVOMIND_P06_BUDGET_LOCK")
    if not marker or not Path(marker).is_file() or Path(marker).name!="GENESIS-11-budget.lock":
        raise ValueError("Run live phases through AutoResearch")
    assert meta()==__import__("autoresearch.runner",fromlist=["read"]).read(root/"meta.json")
    if phase=="dev":
        development(root)
    elif phase=="test":
        evaluation(root)
    else:
        raise ValueError(phase)


if __name__=="__main__":
    main()
