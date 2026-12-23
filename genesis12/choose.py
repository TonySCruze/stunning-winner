from pathlib import Path
import sys,math
from autoresearch.runner import read,save,digest
from .engine import ARMS,schedule,keep
from .interaction import summarize
from .world import cases
from .prepare import meta


def choose(root):
    info=meta()
    assert info==read(root/"meta.json")
    d=read(root/"dev-evidence.json")
    assert d["parameters"]["trainable"]==2654208 and len(d["paths"])==72
    dev=list(cases("dev"))
    base=summarize(dev,d["baseline"])
    assert base==d["baseline_score"]
    selected={}
    hashes={}
    for arm in ARMS:
        previous=base
        selected[arm]=None
        for b,r in enumerate(d["arms"][arm]):
            assert summarize(dev,r["development"])==r["metrics"]
            assert summarize([c for c,_ in schedule()[b]],r["wake"])==r["wake_score"]
            assert len(r["fit"]["history"])==6
            assert all(math.isfinite(h["gradient"]) for h in r["fit"]["history"])
            file=root/f"{arm}-{b}.pt"
            assert digest(file)==r["sha"]
            hashes[file.name]=r["sha"]
            accepted=keep(previous,r["metrics"])
            assert accepted==r["accepted"]
            if accepted:
                selected[arm]=b
                previous=r["metrics"]
    return dict(**info,selected=selected,hashes=hashes,evidence=digest(root/"dev-evidence.json"))


if __name__=="__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
