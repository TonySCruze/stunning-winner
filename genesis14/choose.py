from pathlib import Path
import sys,math
from autoresearch.runner import read,save,digest
from .prepare import meta
from .engine import keep,canonical
from .world import jobs
from .interaction import probe_score,corrections
from .retention import retention,retain_score,old13,score13


def check_metrics(check):
    return dict(goal=probe_score(list(jobs("dev")),check["goal"]),
                retention=retain_score(retention("dev"),check["retention"]),
                retention13=score13(old13("dev"),check["retention13"]))


def choose(root):
    info=meta()
    assert info==read(root/"meta.json")
    d=read(root/"dev-evidence.json")
    base=check_metrics(d["baseline"])
    assert base==d["baseline_score"]
    prev=base
    selected=None
    hashes={}
    for b,r in enumerate(d["blocks"]):
        js=list(jobs("train",b))
        expected=[canonical(js[i]) for i in (4,5,6,7,8,9)]
        for i,tr in zip((3,4 if b%2==0 else 1),r["wake"],strict=True):
            rows=corrections(js[i],tr)
            e=next((x for x in rows if x["outcome"]!="correct"),rows[-1])
            expected.append(dict(prompt_chat=e["prompt_chat"],answer=e["answer"],source="wake"))
        assert expected==r["examples"]
        assert len(r["fit"]["history"])==8
        assert all(math.isfinite(h["gradient"]) for h in r["fit"]["history"])
        metrics=check_metrics(r["check"])
        assert metrics==r["metrics"]
        accepted=keep(base,prev,metrics)
        assert accepted==r["accepted"]
        p=root/f"candidate-{b}.pt"
        assert digest(p)==r["sha"]
        hashes[p.name]=r["sha"]
        if accepted:
            selected=b
            prev=metrics
    return dict(**info,selected=selected,hashes=hashes,evidence=digest(root/"dev-evidence.json"))


if __name__=="__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
