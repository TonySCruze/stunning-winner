from pathlib import Path
import sys
from autoresearch.runner import read,save
from .world import jobs
from .interaction import probe_score,rollout_score
from .retention import retention,retain_score,old13,score13


def score_all(root):
    raw=read(root/"test.json")
    js=list(jobs("test"))
    rs=retention("test")
    r13=old13("test")
    out={}
    expected=[b*10+i for b in range(3) for i in ((0,3,4),(1,5,8),(2,6,7))[b]]
    for arm in ("reference","continued"):
        d=raw[arm]
        goal=probe_score(js,d["goal"])
        old=retain_score(rs,d["retention"])
        mid=score13(r13,d["retention13"])
        assert goal==d["goal_score"] and old==d["retention_score"] and mid==d["retention13_score"]
        assert [r["index"] for r in d["jobs"]]==expected
        roll=[dict(index=r["index"],**rollout_score(js[r["index"]],r["trace"])) for r in d["jobs"]]
        out[arm]=dict(goal=goal,retention=old,retention13=mid,rollouts=roll)
    return out


def summary(data,choices):
    r,c=data["reference"],data["continued"]
    rc=sum(x["completed"] for x in r["rollouts"])
    cc=sum(x["completed"] for x in c["rollouts"])
    passed=(choices["selected"] is not None and cc>rc and c["goal"]["correct"]>=r["goal"]["correct"] and
            c["goal"]["premature"]<=r["goal"]["premature"]+1 and
            c["retention"]["correct"]>=r["retention"]["correct"]-1 and
            c["retention13"]["correct"]>=r["retention13"]["correct"]-1)
    lines=["# GENESIS-14 protected results","",
           "| Arm | Correct | Premature | Redundant | Jobs complete | GENESIS-13 retention | GENESIS-12 retention |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for arm,d in data.items():
        g=d["goal"]
        lines.append(f'| {arm} | {g["correct"]} | {g["premature"]} | {g["redundant"]} | {sum(x["completed"] for x in d["rollouts"])} | {d["retention13"]["correct"]} | {d["retention"]["correct"]} |')
    lines.extend(["","Correct, premature and redundant count next-action outcomes across 30 protected receiving states. Jobs complete counts placement and Done within eight turns across nine rollouts. Each retention column counts correct actions on six fresh probes for that earlier interface.",
                  "","Inspect scenario counts and traces for evidence gathering, rejection recovery and completion."])
    return dict(passed=passed,brief=f"Correct {c['goal']['correct']}/30 vs {r['goal']['correct']}/30, jobs {cc}/9 vs {rc}/9. Prediction {'passed' if passed else 'failed'}."),"\n".join(lines)


if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
