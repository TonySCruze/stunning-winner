from pathlib import Path
import sys
from autoresearch.runner import read,save
from .world import jobs
from .interaction import probe_score,rollout_score
from .retention import retention,retain_score


def score_all(root):
    raw=read(root/"test.json")
    js=list(jobs("test"))
    rs=retention("test")
    out={}
    for arm in ("reference","continued"):
        d=raw[arm]
        goal=probe_score(js,d["goal"])
        old=retain_score(rs,d["retention"])
        assert goal==d["goal_score"] and old==d["retention_score"]
        roll=[dict(index=r["index"],**rollout_score(js[r["index"]],r["trace"])) for r in d["jobs"]]
        out[arm]=dict(goal=goal,retention=old,rollouts=roll)
    return out


def summary(data,choices):
    r,c=data["reference"],data["continued"]
    rc=sum(x["completed"] for x in r["rollouts"])
    cc=sum(x["completed"] for x in c["rollouts"])
    passed=(cc>rc and c["goal"]["correct"]>=r["goal"]["correct"] and
            c["goal"]["premature"]<=r["goal"]["premature"]+1 and
            c["retention"]["correct"]>=r["retention"]["correct"]-1)
    lines=["# GENESIS-13 protected results","",
           "| Arm | New correct | Premature | Redundant | Jobs complete | Old correct |",
           "|---|---:|---:|---:|---:|---:|"]
    for arm,d in data.items():
        g=d["goal"]
        lines.append(f'| {arm} | {g["correct"]} | {g["premature"]} | {g["redundant"]} | {sum(x["completed"] for x in d["rollouts"])} | {d["retention"]["correct"]} |')
    lines.extend(["","Legend: New correct counts valid next actions out of 24 protected receiving probes. Premature counts Done before placement. Redundant counts repeated information requests. Jobs complete counts placement and Done within six turns on nine rollouts. Old correct counts GENESIS-12-style retention actions out of six."])
    return dict(passed=passed,brief=f"New {c['goal']['correct']}/24 vs {r['goal']['correct']}/24, jobs {cc}/9 vs {rc}/9. Prediction {'passed' if passed else 'failed'}."),"\n".join(lines)


if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
