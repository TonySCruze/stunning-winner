"""Read-only transfer measurement. No optimizer or checkpoint selection."""
from autoresearch.runner import save
from genesis11.usage import peak_bytes
from .model import setup
from .world import jobs
from .interaction import probes,rollouts,probe_score,rollout_score


def measure(root,split):
    model,tok,paths=setup()
    js=list(jobs(split))
    p=probes(model,tok,js)
    runs={}
    for world in ("schedule","records"):
        group=[j for j in js if j.world==world]
        runs[world]=rollouts(model,tok,group)
    result=dict(probes=p,rollouts=runs,paths=paths,peak_bytes=peak_bytes())
    result["scores"]=scores(js,result)
    save(root/("dev-evidence.json" if split=="dev" else "test.json"),result)


def scores(js,raw):
    p=probe_score(js,raw["probes"])
    out={}
    for world in ("schedule","records"):
        group=[j for j in js if j.world==world]
        traces=raw["rollouts"][world]["rows"]
        out[world]=[rollout_score(j,t) for j,t in zip(group,traces,strict=True)]
    return dict(probes=p,rollouts=out)

def scores(js,raw):
    p=probe_score(js,raw["probes"])
    out={}
    for world in ("schedule","records"):
        group=[j for j in js if j.world==world]
        out[world]=[rollout_score(j,t) for j,t in zip(group,raw["rollouts"][world]["rows"],strict=True)]
    return dict(probes=p,rollouts=out)
