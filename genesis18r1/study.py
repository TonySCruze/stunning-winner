from pathlib import Path
import os,sys
from autoresearch.runner import read,save,digest
from .prepare import meta,ORIGINAL
from .world import jobs,anchors
from genesis18.engine import by_world,metrics
from genesis18.interaction import rollouts,goal_probes
from genesis18.retention import probe
from genesis18.model import setup,BASE15,SHA15
from genesis11.model import state,restore

def checks(model,tok):
    js=list(jobs())
    runs={w:rollouts(model,tok,g) for w,g in by_world(js).items()}
    raw=dict(rollouts=runs,goals=goal_probes(model,tok,js),retention=probe(model,tok,anchors()))
    return dict(raw=raw,metrics=metrics(js,raw,anchors()))

def evaluate(root):
    import torch
    m=meta()
    model,tok,_,_=setup()
    init=state(model)
    out={}
    for arm in ("reference","parent","continued"):
        restore(model,init)
        if arm=="reference":
            assert digest(BASE15)==SHA15
            restore(model,torch.load(BASE15,weights_only=True,map_location="cpu")["adapter"])
        elif arm=="continued":
            p=Path(m["candidate"])
            assert digest(p)==m["candidate_sha"]
            restore(model,torch.load(p,weights_only=True,map_location="cpu")["adapter"])
        out[arm]=checks(model,tok)
        save(root/"test.json",out)
    from genesis11.usage import peak_bytes
    save(root/"evaluation-usage.json",dict(peak_bytes=peak_bytes()))

if __name__=="__main__":
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=="verify":
        from .score import score_all
        assert score_all(root)==read(Path("research/GENESIS-18R1.json"))
    else:
        marker=os.environ.get("EVOMIND_P06_BUDGET_LOCK")
        if not marker or not Path(marker).is_file() or Path(marker).name!="GENESIS-18R1-budget.lock":
            raise ValueError("Run through AutoResearch")
        assert meta()==read(root/"meta.json")
        if phase=="dev":
            save(root/"dev.json",meta())
        elif phase=="test":
            evaluate(root)
        else:
            raise ValueError(phase)
