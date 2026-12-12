import sys
from pathlib import Path
from autoresearch.runner import save,read
from lineage.store import Store,digest
from life.choose import skills
from .study import ARMS,curriculum
from .world import SEEDS,schedule,replay,closing,metrics,apply
from .prepare import source


def measure(folder,k,split,practice):
    logs = {}
    scores = {}
    for arm in ARMS:
        log = read(folder/f"{split}-{arm}.json")
        logs[arm] = replay(schedule(k,split),closing(practice),arm,log)
        scores[arm] = metrics(log)
    paired = read(folder/f"{split}-paired.json")
    missed = [d for d in logs["A"] if len(d["attempts"])==2]
    assert len(missed)==len(paired)
    hits = [apply(d["order"],d["attempts"][1]["before"].copy(),t,"D")[0]
            for d,t in zip(missed,paired)]
    return dict(logs=logs,scores=scores,paired=paired,hits=hits)


def choose(root):
    choices = {}
    for k in SEEDS:
        folder = root/k
        origin = source(k)[1]
        assert origin==read(root/f"{k}.json")
        practice = read(folder/"practice.json")
        branch = Store(folder/"D")
        data = branch.read()
        branch.checkpoint(data["sha"])
        assert data["parent"]==origin["parent"] and data["rows"]==curriculum(k,origin,practice)
        costs = data["costs"]
        assert (costs["parameters"],costs["trainable"])==(134515008,3540096)
        assert [s["experience"] for s in costs["history"]]==[r["id"] for r in data["rows"]]*6
        dev = measure(folder,k,"dev",practice)
        prior,new = [skills(read(folder/f"{a}-skills.json")) for a in "AD"]
        lost = [name for name in prior if prior[name] and not new[name]]
        scores = dev["scores"]
        eligible = (not set(lost).difference({"incidental"}) and scores["D"]["done"]>=scores["A"]["done"]
                    and sum(dev["hits"])>scores["A"]["recovered"])
        choices[k] = dict(parent=origin["parent"],sha=data["sha"],manifest=digest(branch.manifest),
                          practice=digest(folder/"practice.json"),scores=scores,paired=dev["hits"],
                          before=prior,after=new,lost=lost,eligible=eligible)
    return choices


if __name__=="__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
