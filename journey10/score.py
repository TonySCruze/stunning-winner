from .choose import *
from lineage.store import Store


def data(root):
    runs = {p.stem:json.loads(p.read_text()) for p in sorted(root.glob("[123]-*.json"))}
    changes = {}
    for arm in ("base","line"):
        for aid in ("0","1"):
            seen = set()
            previous = {}
            for i in range(1,4):
                key = f"{i}-{arm}-{aid}"
                rows = runs[key]["responses"]
                base = runs[f"{i}-base-{aid}"]["responses"]
                changes[key] = dict(
                    ahead=[k for k,r in rows.items() if r["correct"] and not base[k]["correct"]],
                    behind=[k for k,r in rows.items() if not r["correct"] and base[k]["correct"]],
                    lost=[k for k,r in previous.items() if r["correct"] and not rows[k]["correct"]],
                    gained=[k for k,r in previous.items() if not r["correct"] and rows[k]["correct"]],
                    recovered=[k for k in seen if not previous[k]["correct"] and rows[k]["correct"]])
                changes[key]["recovered"].sort()
                previous = rows
                seen.update(k for k,r in rows.items() if r["correct"])
    return dict(state=Store(root).read(), runs=runs, changes=changes)


def summary(d, lock):
    delta = d["changes"]
    final = delta["3-line-0"]
    gains = [k for k in final["ahead"] if not k.startswith("U")]
    losses = [k for key,r in delta.items() if "line" in key for k in r["lost"]]
    damage = [k for key,r in delta.items() if "line" in key for k in r["behind"] if k.startswith("U")]
    passed = len(set(lock["chain"])) >= 3 and len({k[:-1] for k in gains})>=2 and not losses and not damage
    brief = f"Final unaided advantages {gains}, line losses {losses}, control deficits {damage}, pass {passed}"
    return dict(passed=passed,brief=brief), brief+"\n"


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(json.dumps(data(Path(sys.argv[1])), indent=2, sort_keys=True))

