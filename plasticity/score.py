"""Paired analysis of locked choices against all counterfactuals."""
import json
import statistics
import sys
from collections import Counter
from pathlib import Path
import torch

from replication.score import paired
from .choose import Selector, train
from .study import records, settings
from .task import ACTIONS, CFG, KINDS, STRESS, TEST

METRICS = ("current", "retained", "utility")


def metrics(v):
    return dict(current=v["current"]/v["n"], retained=v["retained"]/v["n"], utility=v["utility"])


def average(seq):
    rows = list(seq)
    return {k: statistics.mean(r[k] for r in rows) for k in METRICS}


def analyze(dev, test, policy):
    settings()
    net, constant = train(dev)
    if policy["constant"] != constant or net.state_dict().keys() != policy["weights"].keys():
        raise ValueError("Comparator mismatch")
    for k,v in net.state_dict().items():
        if not torch.equal(v, torch.tensor(policy["weights"][k])):
            raise ValueError("Selector re-fit mismatch")
    worlds = {s: {} for s in TEST}
    for row in test:
        meta = row["identity"]
        s, k = meta["seed"], meta["kind"]
        choice = policy["choices"][f"{s}-{k}"]
        action = choice["action"]
        if ACTIONS[int(net(torch.tensor(row["features"])).argmax())] != action:
            raise ValueError("Precommitted action mismatch")
        if (meta["parent"] != choice["parent"] or row["features"] != choice["features"]
                or next(iter(row["results"])) != action):
            raise ValueError("Wrong fingerprint, measurement or execution order")
        raw = {a: metrics(row["results"][a]) for a in ACTIONS}
        worlds[s][k] = dict(**raw, selector=raw[action], uniform=average(raw.values()),
                            ceiling=max(raw.values(), key=lambda x:x["utility"]), pick=action)
    names = (*ACTIONS, "selector", "uniform", "ceiling")
    summary = {}
    for k in (*KINDS, STRESS):
        summary[k] = {a: average(w[k][a] for w in worlds.values()) for a in names}
        summary[k]["choices"] = dict(Counter(w[k]["pick"] for w in worlds.values()))
    per_world = {}
    for seed, w in worlds.items():
        m = {a: average(w[k][a] for k in KINDS) for a in names}
        m["shuffled"] = average(w[k][w[j]["pick"]] for k in KINDS for j in KINDS)
        per_world[seed] = m
    combined = {a: average(w[a] for w in per_world.values()) for a in (*names, "shuffled")}
    gains = {a: paired([w["selector"]["utility"]-w[a]["utility"] for w in per_world.values()])
             for a in combined if a != "selector"}
    modes = set()
    for k in KINDS:
        c = summary[k]["choices"]
        most = [a for a,n in c.items() if n == max(c.values())]
        if len(most) == 1:
            modes.add(most[0])
    passed = gains[constant]["low"] > 0 and gains["full"]["low"] > 0 and len(modes) >= 2
    return dict(conditions=summary, pooled=combined, world_means=per_world, gains=gains,
                distinct_unique_modes=sorted(modes), constant=constant, passed=passed)


def main(folder):
    dev, test = records(folder, True), records(folder, False)
    policy = json.loads(Path("research/H4-P02-choices.json").read_text())
    analysis = analyze(dev, test, policy)
    report = dict(config=CFG, torch=str(torch.__version__), analysis=analysis,
                  development=dev, test=test)
    (folder/"results.json").write_text(json.dumps(report, allow_nan=False, indent=2))
    print("Criterion", analysis["passed"])
    for name, m in analysis["pooled"].items():
        print(name, [round(100*v, 2) for v in m.values()], analysis["gains"].get(name))
    for k, m in analysis["conditions"].items():
        print(k, m["choices"], "selector", m["selector"],
              "freeze", m["freeze"], "fixed", m[analysis["constant"]], "full", m["full"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
