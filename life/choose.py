import sys
import re
from pathlib import Path
from autoresearch.runner import save, read
from lineage.store import Store, digest
from .prepare import SEEDS, parent
from .study import ARMS, lessons, orders, QUESTIONS
from .world import replay
from .policy import Policy


def skills(probes):
    assert probes.keys() == QUESTIONS.keys()
    patterns = dict(instruction=r"garden[.!]?", clarification=r".*\b(each|per|one|single|individual)\b.*\?",
                    operation=r".*\b(divide|division|dividing)\b.*", incidental=r".*\brome\b.*")
    result = {}
    for k,t in probes.items():
        x = t["text"].lower().strip()
        ok = re.fullmatch(patterns[k],x,re.S) and not re.search(r"\b(not|instead|or|multiply|addition|subtraction)\b",x)
        if k == "clarification":
            ok = ok and re.search(r"price|cost|how much",x)
        result[k] = bool(ok and not t["capped"])
    return result


def metrics(days):
    attempts = [d["attempts"] for d in days]
    return dict(done=sum(d["done"] for d in days), changed=sum(d["done"] for d in days[2:]),
                first=sum(d["done"] and len(a)==1 for d,a in zip(days,attempts)),
                recovered=sum(d["done"] and len(a)==2 for d,a in zip(days,attempts)),
                retries=sum(len(a)-1 for a in attempts),
                repeats=sum(len(a)==2 and a[0]["turn"]["text"]==a[1]["turn"]["text"] for a in attempts),
                recall=sum(bool(t["memory"]) for a in attempts for t in a),
                curve=[int(d["done"]) for d in days])


def choose(root):
    result = {}
    for k in SEEDS:
        origin = parent(k)[1]
        assert origin == read(root/f"{k}.json")
        initial = read(root/f"{k}-initial.json")
        result[k] = {}
        for arm in ARMS:
            branch = Store(root/k/arm)
            data = branch.read()
            assert data["origin"] == origin and data["arm"] == arm
            branch.checkpoint(data["sha"])
            if arm in "AB":
                assert data["sha"] == origin["anchor"]["after"] and not data["lessons"]
            else:
                assert data["lessons"] == lessons(k,initial,arm)
                costs = data["costs"]
                assert (costs["parameters"],costs["trainable"]) == (134515008,3540096)
                assert [h["experience"] for h in costs["history"]] == [r["id"] for r in data["lessons"]]*(48//len(data["lessons"]))
            log = replay(read(branch.root/"dev.json"))
            assert log[:4] == initial and [d["order"] for d in log] == orders(k,"dev")
            row = dict(sha=data["sha"],manifest=digest(branch.manifest), diary=digest(branch.root/"dev.json"),
                       skills=skills(read(branch.root/"skills.json")), **metrics(log[4:]))
            assert row["recall"] == (4+row["retries"] if arm=="B" else 0)
            result[k][arm] = row
            row["policy"] = Policy().assess(result[k]["A"],row)
    return result


if __name__ == "__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
