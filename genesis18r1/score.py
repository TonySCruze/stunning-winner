from pathlib import Path
import sys
from autoresearch.runner import read,save
from genesis18.engine import metrics
from .world import jobs,anchors

def score_all(root):
    raw=read(root/"test.json")
    out={}
    for arm in ("reference","parent","continued"):
        m=metrics(list(jobs()),raw[arm]["raw"],anchors())
        assert m==raw[arm]["metrics"]
        out[arm]=m
    return out

def summary(data,choices):
    r,p,c=(data[a] for a in ("reference","parent","continued"))
    rh,ph,ch=(x["worlds"]["review"] for x in (r,p,c))
    rp=r["completed"]-rh["completed"]
    cp=c["completed"]-ch["completed"]
    passed=(ch["completed"]>=3 and ch["completed"]>rh["completed"] and
            ch["completed"]>ph["completed"] and cp>=rp-1 and
            c["premature"]<=r["premature"]+1 and
            c["retention"]["correct"]>=r["retention"]["correct"]-1)
    lines=["# GENESIS-18R1 | Frozen comparison","","| Arm | Review | Practice | Premature | Retention |",
           "|---|---:|---:|---:|---:|"]
    for arm,d in data.items():
        a=d["worlds"]["review"]
        lines.append(f'| {arm} | {a["completed"]}/4 | {d["completed"]-a["completed"]}/3 | {d["premature"]}/7 | {d["retention"]["correct"]}/6 |')
    lines.extend(["","Review counts held-out record jobs. Practice counts one job in each of three worlds. Premature counts early stops across all seven jobs. Retention counts correct actions on six fresh recovery probes. Completion includes valid partial reports when a required source is unavailable.",
        "","The prediction requires at least three review completions and more than both frozen arms, practice within one of reference, at most one additional premature stop, and retention within one of reference."])
    return dict(passed=passed,brief=f"Review {ch['completed']}/4 vs {rh['completed']}/4 reference and {ph['completed']}/4 parent. Prediction {'passed' if passed else 'failed'}."),"\n".join(lines)

if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
