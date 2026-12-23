from pathlib import Path
import sys
from autoresearch.runner import read,save
from .world import jobs
from .interaction import probe_score,rollout_score
from .retention import retention12,summarize,old14,score14
from .engine import protected_indices


def score_all(root):
    raw=read(root/"test.json")
    js=list(jobs("test"))
    indices=protected_indices()
    out={}
    for arm in ("reference","continued"):
        d=raw[arm]
        goal=probe_score(js,d["goal"])
        old=summarize(retention12("test"),d["retention"])
        mid=score14(old14("test"),d["retention14"])
        assert goal==d["goal_score"] and old==d["retention_score"] and mid==d["retention14_score"]
        assert [r["index"] for r in d["jobs"]]==indices
        roll=[]
        for r in d["jobs"]:
            tr=r["trace"]
            metrics=rollout_score(js[r["index"]],tr)
            errors=sum(x["outcome"] in ("wrong","invalid","redundant","extra") for x in tr["rows"])
            roll.append(dict(index=r["index"],errors=errors,**metrics))
        out[arm]=dict(goal=goal,retention=old,retention14=mid,rollouts=roll)
    return out


def summary(data,choices):
    r,c=data["reference"],data["continued"]
    rc=sum(x["completed"] for x in r["rollouts"])
    cc=sum(x["completed"] for x in c["rollouts"])
    passed=(choices["selected"] is not None and cc>rc and c["goal"]["correct"]>=r["goal"]["correct"] and
            c["goal"]["premature"]<=r["goal"]["premature"]+1 and
            c["retention"]["correct"]>=r["retention"]["correct"]-1 and
            c["retention14"]["correct"]>=r["retention14"]["correct"]-1)
    lines=["# GENESIS-15 protected results","",
           "| Arm | Correct | Premature | Redundant | Recovered jobs | GENESIS-14 retention | GENESIS-12 retention |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for arm,d in data.items():
        g=d["goal"]
        lines.append(f'| {arm} | {g["correct"]} | {g["premature"]} | {g["redundant"]} | {sum(x["completed"] for x in d["rollouts"])} | {d["retention14"]["correct"]} | {d["retention"]["correct"]} |')
    lines.extend(["","Correct, premature and redundant count outcomes across 30 protected next-action probes. Recovered jobs count successful completion within eight turns on nine rollouts that begin after a supplied failed call. Each retention column counts correct actions on six fresh probes.",
                  "","Inspect the traces for repeated errors and successful corrections. Supplied failures are distinguished from errors generated during the rollout."])
    return dict(passed=passed,brief=f"Recovered {cc}/9 vs {rc}/9, correct {c['goal']['correct']}/30 vs {r['goal']['correct']}/30. Prediction {'passed' if passed else 'failed'}."),"\n".join(lines)


if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
