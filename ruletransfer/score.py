import sys
from pathlib import Path
from autoresearch.runner import read, save

def counts(record):
    result = {}
    for item in record["outcomes"]:
        result.setdefault(item["kind"], 0)
        a, b = item["logits"]
        result[item["kind"]] += int(a != b and int(b > a) == item["answer"])
    return result

def summary(data, lock):
    results = {str(w): {a: counts(r) for a in ("frozen","target","related")
                        for r in data["test"] if r["world"] == w and r["arm"] == a and r["stage"] in (0,2)}
               for w in (601,602,603)}
    wins = sum(x["related"]["transfer"] > max(x[a]["transfer"] for a in ("frozen","target")) for x in results.values())
    passed = wins >= 2 and sum(x["related"]["transfer"]-x["target"]["transfer"] for x in results.values()) > 0
    brief = f"Related tasks beat both controls in {wins}/3 worlds. Prediction passed: {passed}."
    return dict(passed=passed, brief=brief, final=results), brief+chr(10)

if __name__ == "__main__":
    root = Path(sys.argv[1])
    save(Path(sys.argv[2]), {phase: read(root/f"{phase}.json") for phase in ("dev","test")})
