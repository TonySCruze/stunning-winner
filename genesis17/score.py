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
    for arm in ("reference","continued"):
        d=raw[arm]
        m=metrics(js,d["raw"],anchors("test"))
        assert m==d["metrics"]
        out[arm]=m
    return out


def summary(data,choices):
    r,c=data["reference"],data["continued"]
    rh,ch=r["worlds"]["audit"],c["worlds"]["audit"]
    rg,cg=r["goals"].get("audit",{}),c["goals"].get("audit",{})
    rp=r["completed"]-rh["completed"]
    cp=c["completed"]-ch["completed"]
    passed=(choices["selected"] is not None and ch["completed"]>=4 and ch["completed"]>rh["completed"] and
            cg.get("correct",0)>=rg.get("correct",0) and ch["premature"]<=rh["premature"]+1 and
            cp>=rp-2 and c["retention"]["correct"]>=r["retention"]["correct"]-1)
    lines=["# GENESIS-17 protected results","",
           "| Arm | Audit jobs | Audit goals | Practice jobs | Retention |",
           "|---|---:|---:|---:|---:|"]
    for arm,d in data.items():
        a=d["worlds"]["audit"]
        lines.append(f'| {arm} | {a["completed"]} | {d["goals"]["audit"].get("correct",0)} | {d["completed"]-a["completed"]} | {d["retention"]["correct"]} |')
    lines.extend(["","Audit jobs count completed held-out tasks out of six. Audit goals count correct multiple-choice success conditions out of six. Practice jobs count completions across 18 fresh tasks in three practiced worlds. Retention counts correct GENESIS-15-style actions on six fresh probes.",
                  "","The prediction requires at least four audit completions and more than the reference, no loss in audit goal recognition, at most one additional premature audit stop, at most two lost practice completions and at most one lost retention credit."])
    return (dict(passed=passed,brief=f"Audit jobs {ch['completed']}/6 vs {rh['completed']}/6. Transfer prediction {'passed' if passed else 'failed'}."),
        "\n".join(lines))


if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
