from pathlib import Path
import sys
from autoresearch.runner import read,save
from .engine import metrics
from .world import jobs
from .retention import anchors

def score_all(root):
    raw=read(root/"test.json")
    js=list(jobs("test"))
    out={}
    for arm in ("reference","parent","continued"):
        d=raw[arm]
        m=metrics(js,d["raw"],anchors("test"))
        assert m==d["metrics"]
        out[arm]=m
    return out

def summary(data,choices):
    r,p,c=(data[a] for a in ("reference","parent","continued"))
    rh,ph,ch=(x["worlds"]["review"] for x in (r,p,c))
    rp=r["completed"]-rh["completed"]
    cp=c["completed"]-ch["completed"]
    passed=(choices["selected"] is not None and ch["completed"]>=4 and ch["completed"]>rh["completed"]
            and ch["completed"]>ph["completed"] and cp>=rp-2
            and c["premature"]<=r["premature"]+1
            and c["retention"]["correct"]>=r["retention"]["correct"]-1)
    lines=["# GENESIS-18 protected results","","| Arm | Held-out review | Practice | Premature | Retention |",
           "|---|---:|---:|---:|---:|"]
    for arm,d in data.items():
        a=d["worlds"]["review"]
        lines.append(f'| {arm} | {a["completed"]} | {d["completed"]-a["completed"]} | {d["premature"]} | {d["retention"]["correct"]} |')
    lines.extend(["","Held-out review and retention each have six cases. Practice has 18 jobs across three worlds. Premature counts early stops across all 24 jobs. A completed job includes a supported full record or an honest partial record with the unavailable field identified.",
                  "","The prediction requires four or more held-out completions, more than both the parent and reference, practice within two of reference, at most one additional premature stop, and retention within one of reference."])
    return dict(passed=passed,brief=f"Review {ch['completed']}/6 vs {rh['completed']}/6 reference and {ph['completed']}/6 parent. Prediction {'passed' if passed else 'failed'}."),"\n".join(lines)

if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
