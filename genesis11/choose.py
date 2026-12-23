"""Recompute development decisions without using protected outcomes."""
from pathlib import Path
from dataclasses import asdict
import math,sys
from autoresearch.runner import read,save,digest
from .engine import ARMS,accepted
from .interaction import score
from .world import jobs,schedule
from .prepare import meta


def choose(root):
    info=meta()
    assert info==read(root/"meta.json")
    data=read(root/"development.json")
    assert data["parameters"]["trainable"]==2654208
    assert len(data["paths"])==72
    dev=list(jobs("dev"))
    base=score(dev,data["baseline"])
    assert base==data["baseline_score"]
    result={}
    hashes={}
    for arm in ARMS:
        previous=base
        chosen=None
        result[arm]=[]
        for b,r in enumerate(data["arms"][arm]):
            assert score(list(jobs("train",b)),r["wake"])==r["wake_score"]
            metrics=score(dev,r["development"])
            assert metrics==r["metrics"]
            keep=accepted(previous,metrics)
            assert keep==r["accepted"]
            file=root/f"{arm}-{b}.pt"
            assert digest(file)==r["sha"]
            hashes[f"{arm}-{b}"]=r["sha"]
            assert len(r["fit"]["history"])==8
            for step,(current,replay) in zip(r["fit"]["history"],schedule()[b],strict=True):
                assert len(step["examples"])==1+len(replay)
                assert math.isfinite(step["gradient"])
                assert all(math.isfinite(e["language"]) and math.isfinite(e["jepa"]) for e in step["examples"])
            if keep:
                previous=metrics
                chosen=b
            result[arm].append(chosen)
    return dict(**info,arms=result,hashes=hashes,development=digest(root/"development.json"))


if __name__=="__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
