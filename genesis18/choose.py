from pathlib import Path
import sys,math
from autoresearch.runner import read,save,digest
from .prepare import meta
from .engine import guided,wake_jobs,wake_examples,metrics,keep
from .world import jobs
from .retention import anchors


def choose(root):
    info=meta()
    assert info==read(root/"meta.json")
    d=read(root/"dev-evidence.json")
    js=[j for j in jobs("dev") if j.world in ("visit","stock","meeting")]
    rs=anchors("dev")
    base=metrics(js,d["baseline"],rs)
    assert base==d["baseline_score"]
    prev=base
    selected=None
    hashes={}
    assert len(d["blocks"])==3
    for b,r in enumerate(d["blocks"]):
        expected=guided(b)+wake_examples(wake_jobs(b),r["wake"]["rows"])
        assert expected==r["examples"] and len(expected)==8
        assert len(r["fit"]["history"])==8
        assert all(math.isfinite(h["gradient"]) for h in r["fit"]["history"])
        m=metrics(js,r["check"],rs)
        assert m==r["metrics"]
        accepted=keep(base,prev,m)
        assert accepted==r["accepted"]
        p=root/f"candidate-{b}.pt"
        assert digest(p)==r["sha"]
        hashes[p.name]=r["sha"]
        if accepted:
            selected=b
            prev=m
    return dict(**info,selected=selected,hashes=hashes,evidence=digest(root/"dev-evidence.json"))


if __name__=="__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
