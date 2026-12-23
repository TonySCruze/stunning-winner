from pathlib import Path
import sys,math
from autoresearch.runner import read,save,digest
from .prepare import meta
from .engine import keep,canonical,CANONICAL,wake_indices
from .world import jobs
from .interaction import probe_score,corrections
from .retention import retention12,summarize,old14,score14
from .batching import compare
from .interaction import BATCH


def check_metrics(check):
    return dict(goal=probe_score(list(jobs("dev")),check["goal"]),
                retention=summarize(retention12("dev"),check["retention"]),
                retention14=score14(old14("dev"),check["retention14"]))


def choose(root):
    info=meta()
    assert info==read(root/"meta.json")
    bench=read(root/"batch-check.json")
    assert BATCH==4 and bench["equivalent"] and compare(bench)
    js=list(jobs("dev"))[:8]
    probe_score(js,bench["probe2"])
    probe_score(js,bench["probe4"])
    d=read(root/"dev-evidence.json")
    base=check_metrics(d["baseline"])
    assert base==d["baseline_score"]
    prev=base
    selected=None
    hashes={}
    assert len(d["blocks"])==3
    for b,r in enumerate(d["blocks"]):
        js=list(jobs("train",b))
        expected=[canonical(js[i]) for i in CANONICAL]
        for i,tr in zip(wake_indices(b),r["wake"],strict=True):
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
    return dict(**info,selected=selected,hashes=hashes,evidence=digest(root/"dev-evidence.json"),
                batch_check=digest(root/"batch-check.json"))


if __name__=="__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
