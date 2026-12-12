import sys
from pathlib import Path
from autoresearch.runner import save,digest
from .prepare import check,parents,store
from .material import SEEDS,CONFIG,REPLAY,RUN


def choose(root):
    decisions={}
    for k,seed in SEEDS.items():
        state=check(k)
        c=state["candidates"][RUN]
        before=parents()[k]["checkpoint"]
        assert c["parent"]==before!=c["checkpoint"]
        assert c["request"]["training"]==CONFIG and c["request"]["rehearsal"]==REPLAY
        assert len(c["costs"]["history"])==CONFIG["steps"]
        store(k).checkpoint(c["checkpoint"])
        # Evaluate the sole candidate regardless of later native adjudication.
        decisions[k]=dict(identity=state["individual"],lineage=state["id"],seed=seed,
            inherited=parents()[k]["parent"],before=before,after=c["checkpoint"],
            inputs=c["inputs_sha256"],baseline=digest(root/f"{k}-before.json"))
    return decisions


if __name__=="__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
