import sys
from pathlib import Path
from autoresearch.runner import read,save
from lineage.store import Store,digest
from life.prepare import parent
from .world import SEEDS


def source(k):
    s = Store(Path("runs/LIFE-01")/k/"D")
    lock = read(Path("research/LIFE-01-choices.json"))[k]["D"]
    assert digest(s.manifest)==lock["manifest"] and digest(s.root/"dev.json")==lock["diary"]
    assert s.read()["origin"]==parent(k)[1]
    path = s.checkpoint(lock["sha"])
    return path,dict(individual=k,seed=SEEDS[k],parent=lock["sha"],manifest=lock["manifest"],
                     ancestry=s.read()["origin"],stock=read(s.root/"dev.json")[-1]["closing"],
                     lessons=s.read()["lessons"])


if __name__=="__main__":
    for k in SEEDS:
        save(Path(sys.argv[1])/f"{k}.json",source(k)[1])
