from pathlib import Path
import sys
from autoresearch.runner import read,save
from .choose import choose, metrics
from .prepare import SEEDS
from .study import ARMS, orders
from .world import replay


def score(root):
    choices = choose(root)
    assert choices == read(Path("research/LIFE-01-choices.json"))
    evidence = {}
    for k in SEEDS:
        evidence[k] = {}
        for arm in ARMS:
            folder = root/k/arm
            days = replay(read(folder/"test.json"))
            assert [d["order"] for d in days] == orders(k,"test")
            row = metrics(days)
            assert row["recall"] == (sum(len(d["attempts"]) for d in days[1:]) if arm=="B" else 0)
            evidence[k][arm] = dict(test=days, metrics=row, dev=read(folder/"dev.json"),
                                    lineage=read(folder/"lineage.json"), probes=read(folder/"skills.json"))
    return evidence


def summary(data, choices):
    passed = all(choices[k]["D"]["policy"]["eligible"] and
                 data[k]["D"]["metrics"]["done"] >= data[k]["A"]["metrics"]["done"]+2 and
                 data[k]["D"]["metrics"]["changed"] >= 1 for k in SEEDS)
    brief = "LIFE-01 replicated prediction " + ("met" if passed else "failed")
    lines = [f"- {k} {a} delivered {data[k][a]['metrics']['done']}/4 protected orders."
             for k in SEEDS for a in ARMS]
    return dict(passed=passed,brief=brief), "# "+brief+"\n\n"+"\n".join(lines)


if __name__ == "__main__":
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
