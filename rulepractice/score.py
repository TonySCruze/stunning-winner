import sys
from pathlib import Path
from autoresearch.runner import read,save
from ruletransfer.score import counts

def summary(data,lock):
    metrics=[dict(world=r["world"],arm=r["arm"],stage=r["stage"],**counts(r)) for r in data["test"]]
    def passes(arm):
        wins=0
        for w in (601,602,603):
            before,_,after=[r for r in metrics if r["arm"]==arm and r["world"]==w]
            wins+=after["transfer"]>=20 and after["transfer"]>before["transfer"] and after["familiar"]>32 and after["exact"]>before["exact"]
        return wins
    wins={a:passes(a) for a in ("target","related")}
    passed=max(wins.values())>=2
    brief=f"Additional practice passed in these counts of three protected assignments: {wins}."
    return dict(passed=passed,brief=brief,metrics=metrics),brief+chr(10)

if __name__=="__main__":
    root=Path(sys.argv[1])
    save(Path(sys.argv[2]),{phase:read(root/f"{phase}.json") for phase in ("dev","test")})
