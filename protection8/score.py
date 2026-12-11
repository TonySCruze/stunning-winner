import sys
from pathlib import Path
from autoresearch.runner import read,save
from .design import ARMS

def analyze(records):
    metrics=[]
    for r in records:
        parent=next(x for x in records if x["world"]==r["world"] and x["arm"]=="baseline")
        def hits(indices): return sum(o["credit"] for o in r["outcomes"] if o["i"] in indices)
        old_good=[o["i"] for o in parent["outcomes"][:8] if o["credit"]]
        control_good=[o["i"] for o in parent["outcomes"][10:] if o["credit"]]
        metrics.append(dict(world=r["world"],arm=r["arm"],old=hits(range(8)),new=hits((8,9)),old_baseline=len(old_good),old_lost=len(old_good)-hits(old_good),control_baseline=len(control_good),control_lost=len(control_good)-hits(control_good)))
    return metrics

def summary(data,lock):
    metrics=analyze(data["test"])
    def better(candidate,control):
        wins=0
        for w in range(3):
            a=next(r for r in metrics if r["world"]==w and r["arm"]==candidate)
            b=next(r for r in metrics if r["world"]==w and r["arm"]==control)
            wins+=a["old_lost"]<b["old_lost"] and a["new"]>=b["new"] and a["new"]>0
        return wins
    comparisons={"ewc_vs_ordinary":better("ewc","ordinary"),"ewc_replay_vs_replay":better("ewc_replay","replay"),"der_vs_ordinary":better("der","ordinary"),"si_vs_ordinary":better("si","ordinary"),"combined_vs_ordinary":better("combined","ordinary")}
    brief=f"Protection wins (fewer old losses without fewer new answers) out of three worlds: {comparisons}."
    return dict(passed=max(comparisons.values())>=2,brief=brief,metrics=metrics,comparisons=comparisons),brief+chr(10)

if __name__=="__main__":
    root=Path(sys.argv[1])
    save(Path(sys.argv[2]),{phase:read(root/f"{phase}.json") for phase in ("dev","test")})
