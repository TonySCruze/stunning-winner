"""Recompute gates using world-level fractions and independent variance arithmetic."""
import math
from statistics import fmean


def check(ok):
    if not ok:
        raise ValueError("Invalid H4-P04 evidence")


def summarize(data, lock):
    check(lock["rate"] in (.001, .01))
    totals = {str(r): 0 for r in (.001, .01)}
    for row, (s, r) in zip(data["dev"], [(s, r) for s in range(501, 511) for r in (.001, .01)], strict=True):
        m, g = row["meta"], row["results"]["genuine"]
        check((m["seed"], m["kind"], m["rate"], g["n"], g["total"], g["active"]) ==
              (s, "ID", r, 120, 1099032, 15884))
        totals[str(r)] += g["changed"]
    check(lock == dict(correct=totals, cases=1200, rate=.01 if totals["0.01"] > totals["0.001"] else .001))
    lines = ["# H4-P04 review", "", "| Condition | Route | Both | New conflict | Changed | Return |",
             "|---|---|---:|---:|---:|---:|"]
    groups = {"ID": [], "IDC": []}
    for row, (s, k) in zip(data["test"], [(s, k) for s in range(601, 611) for k in groups], strict=True):
        m, a = row["meta"], row["results"]
        check((m["seed"], m["kind"], m["rate"]) == (s, k, lock["rate"]))
        check(set(a) == {"genuine", "sham", "rule", "freeze"})
        g, sham = a["genuine"], a["sham"]
        check(g["sha256"] == sham["sha256"] and g["current"] == sham["current"])
        check(g["returned"] == a["freeze"]["returned"])
        for arm, v in a.items():
            cue = arm in ("genuine", "sham")
            check(v["total"] == (1099032 if cue else 1083148))
            check(v["active"] == (15884 if cue else 16384 if arm == "rule" and k == "IDC" else 0))
            check(v["n"] == 24 and 0 < v["conflicts"] == g["conflicts"] <= 24)
            if k == "ID" and arm != "genuine":
                check(v["both"] == 0 and v["current"] == v["returned"])
        if k == "ID":
            check(a["freeze"]["current"] == a["rule"]["current"])
        groups[k].append(a)
    gates = {}
    for k, rows in groups.items():
        report = data["conditions"][k]
        for arm in ("genuine", "sham", "freeze", "rule"):
            values = []
            for metric in ("both", "learned", "changed", "retained"):
                d = "n" if metric in ("changed", "retained") else "conflicts"
                value = fmean(a[arm][metric]/a[arm][d] for a in rows)
                check(math.isclose(value, report["means"][arm][metric], abs_tol=1e-12))
                values.append(f"{value:.2%}")
            lines.append(f"| {k} | {arm} | " + " | ".join(values) + " |")
        for arm in ("sham", "rule", "freeze"):
            metric = "learned" if arm == "freeze" else "both"
            ds = [(a["genuine"][metric]-a[arm][metric])/a[arm]["conflicts"] for a in rows]
            avg = fmean(ds)
            delta = 2.2621571628540993 * math.sqrt(sum((x-avg)**2 for x in ds)/90)
            check(all(math.isclose(x, y, abs_tol=1e-12) for x, y in
                      zip(report["paired"][arm], [avg, avg-delta, avg+delta], strict=True)))
            if k == "ID":
                gates[arm] = avg-delta > 0
    lines.append("**Legend.** ID changes observed starts and dynamics. IDC also restricts the channel. "
                 "Route identifies the switching or control strategy. Both and New conflict give the "
                 "percent of conflicting held-out triples solved under both rules or under the new rule, "
                 "respectively. Changed and Return cover all 24 withheld inputs after adaptation and "
                 "after restoring the environment. Each percentage averages ten worlds equally without penalty.")
    g = data["conditions"]["ID"]["means"]["genuine"]
    gates.update(both=g["both"] >= .5, retained=g["retained"] >= .9)
    passed = all(gates.values())
    check(data["passed"] == passed)
    brief = f"ID both {g['both']:.2%}, return {g['retained']:.2%}, passed {passed}"
    return dict(passed=passed, gates=gates, brief=brief), "\n".join(lines + ["", brief, ""])
