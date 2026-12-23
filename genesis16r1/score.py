from pathlib import Path
import sys
from autoresearch.runner import read,save
from .world import jobs
from .engine import scores


def score_all(root):
    raw=read(root/"test.json")
    result=scores(list(jobs("test")),raw)
    assert result==raw["scores"]
    return result


def totals(data,world):
    from collections import Counter
    p=Counter()
    for stage in data["probes"][world].values():
        p.update(stage)
    roll=data["rollouts"][world]
    return dict(correct=p["correct"],premature=p["premature"],redundant=p["redundant"],
                completed=sum(r["completed"] for r in roll),stopped=sum(r["premature"] for r in roll),
                errors=sum(r["errors"] for r in roll),changed=sum(r["changed"] for r in roll))


def summary(data,choices):
    worlds={w:totals(data,w) for w in ("schedule","records")}
    passed=all(v["correct"]>=18 and v["completed"]>=4 and v["premature"]<=1 and v["stopped"]<=1
               for v in worlds.values())
    lines=["# GENESIS-16R1 protected transfer results","",
           "| World | Correct probes | Completed jobs | Premature probes | Premature jobs | Rollout errors |",
           "|---|---:|---:|---:|---:|---:|"]
    for w,v in worlds.items():
        lines.append(f'| {w} | {v["correct"]} | {v["completed"]} | {v["premature"]} | {v["stopped"]} | {v["errors"]} |')
    lines.extend(["","Correct and premature probes count actions on 24 supplied states per world. Completed jobs count confirmation and Done within eight turns on six fresh rollouts per world. Premature jobs stop before confirmation. Rollout errors count wrong, invalid, redundant or extra actions.",
                  "","Each world must reach 18/24 correct probes and 4/6 completed jobs, with at most one premature probe and one premature job. This is a bounded transfer criterion."])
    return dict(passed=passed,worlds=worlds,brief=f"Schedule {worlds['schedule']['completed']}/6, records {worlds['records']['completed']}/6 jobs. Transfer criterion {'passed' if passed else 'failed'}."),"\n".join(lines)


if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
