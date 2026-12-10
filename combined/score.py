"""Paired inference with whole worlds as the replication unit."""
import statistics as st
import sys
from pathlib import Path

from .choose import choose
from .prepare import ARMS, SINGLE, COMBO, DEV, TEST
from .study import LOCK, read, records, write
from .task import parent


def mean(rows):
    return {k: st.mean(r[k] for r in rows) for k in rows[0]}


def metrics(r):
    return dict(current=r["current"]/r["n"], retained=r["retained"]/r["n"],
                utility=r["utility"])


def interval(values):
    m = st.mean(values)
    half = 2.262157163 * st.stdev(values) / len(values)**.5
    return [m, m-half, m+half]


def score(folder):
    lock = read(LOCK)
    if choose(folder) != lock:
        raise ValueError("Selector refit mismatch")
    dev, test = records(folder, DEV), records(folder, TEST)
    hashes = {s: parent(folder, s)[1] for s in (*DEV, *TEST)}
    for row in dev + test:
        m = row["meta"]
        if hashes[m["seed"]] != m["parent"] or set(row["results"]) != set(ARMS):
            raise ValueError("Invalid source or incomplete episode")
    policies = (*ARMS, "selector", "threshold", "hindsight")
    data = {}
    for row in test:
        m, results = row["meta"], row["results"]
        s, k = m["seed"], m["kind"]
        d = lock["choices"][f"{s}-{k}"]
        if m["features"] != d["features"] or next(iter(results)) != d["action"]:
            raise ValueError("Decision mismatch")
        picks = {a: a for a in ARMS}
        picks.update(selector=d["action"], threshold=d["threshold"],
                     hindsight=max(ARMS, key=lambda a: results[a]["utility"]))
        data[s, k] = {p: metrics(results[a]) for p, a in picks.items()}

    def aggregate(keys):
        return {p: mean([data[key][p] for key in keys]) for p in policies}

    conditions = {k: aggregate([(s, k) for s in TEST]) for k in SINGLE + COMBO}
    worlds = {str(s): aggregate([(s, k) for k in COMBO]) for s in TEST}
    overall = {p: mean([w[p] for w in worlds.values()]) for p in policies}
    comparisons = {p: {metric: interval([w["selector"][metric]-w[p][metric]
                                        for w in worlds.values()])
                       for metric in overall[p]} for p in ("channel", "threshold", "freeze")}
    passed = (all(comparisons[p]["utility"][1] > 0 for p in ("channel", "threshold"))
              and all(conditions[k]["selector"]["retained"] >= .90 for k in COMBO)
              and comparisons["freeze"]["current"][0] > 0)
    return dict(passed=passed, combined=overall, comparisons=comparisons,
                conditions=conditions, worlds=worlds, development=dev, test=test)


if __name__ == "__main__":
    write(Path(sys.argv[2]), score(Path(sys.argv[1])))
