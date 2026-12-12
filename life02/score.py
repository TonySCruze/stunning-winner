import sys
from pathlib import Path
from autoresearch.runner import read,save
from .choose import choose,measure
from .world import SEEDS


def score(root):
    assert choose(root)==read(Path("research/LIFE-02-choices.json"))
    result = {}
    for k in SEEDS:
        folder = root/k
        practice = read(folder/"practice.json")
        result[k] = dict(origin=read(root/f"{k}.json"),practice=practice,training=read(folder/"D/lineage.json"),
                         probes={a:read(folder/f"{a}-skills.json") for a in "AD"},
                         dev=measure(folder,k,"dev",practice),test=measure(folder,k,"test",practice))
    return result


def summary(data,choices):
    lines = []
    passed = True
    for k in SEEDS:
        test = data[k]["test"]
        s = test["scores"]
        passed &= (choices[k]["eligible"] and sum(test["hits"])>=s["A"]["recovered"]+2
                   and min(s["D"]["by_team"].values())>4)
        lines.append(f"- {k} trained retries on parent misses {sum(test['hits'])}/{len(test['hits'])}")
    brief = "LIFE-02 recovery prediction "+("met" if passed else "failed")
    return dict(passed=passed,brief=brief),"# "+brief+"\n\n"+"\n".join(lines)


if __name__=="__main__":
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
