"""Independent H4-P03 decision check and compact review report."""
from collections import Counter
from statistics import mean, stdev
from math import isclose, sqrt


def interval(values):
    center = mean(values)
    margin = 2.262157163 * stdev(values) / sqrt(len(values))
    return [100*x for x in (center, center-margin, center+margin)]


def summarize(data, lock):
    worlds = range(501, 511)
    combos = ("ID", "IC", "DC", "IDC")
    kinds = ("clean", "I", "D", "C") + combos
    policies = ("selector", "channel", "threshold", "freeze")
    rows = {(r["meta"]["seed"], r["meta"]["kind"]): r for r in data["test"]}
    keys = {(s, k) for s in worlds for k in kinds}
    if len(data["test"]) != 80 or set(rows) != keys or set(lock["choices"]) != {
            f"{s}-{k}" for s, k in keys}:
        raise ValueError("Incorrect evaluation roster")
    values, counts, misses = {}, {}, []
    for (s, k), row in rows.items():
        d = lock["choices"][f"{s}-{k}"]
        results = row["results"]
        if d["action"] != next(iter(results)) or d["threshold"] != (
                "freeze" if d["features"][1] >= .95 else "channel"):
            raise ValueError("Policy mismatch")
        counts.setdefault(k, Counter())[d["action"]] += 1
        for p in policies:
            arm = {"selector": d["action"], "threshold": d["threshold"]}.get(p, p)
            item = results[arm]
            c, r = item["current"], item["retained"]
            if item["n"] != 24 or not (0 <= c <= 24 and 0 <= r <= 24):
                raise ValueError("Invalid held-out counts")
            values[s, k, p] = dict(current=c/24, retained=r/24,
                                    utility=(3*c+r)/96-.02*(arm != "freeze"))
            if p == "selector" and k in combos and r/24 < .90:
                misses.append(f"{s}-{k} ({r}/24)")

    def average(p, metric, seeds=worlds, conditions=combos):
        return mean(values[s, k, p][metric] for s in seeds for k in conditions)

    contrasts = {}
    for p in policies[1:]:
        contrasts[p] = {}
        for metric in ("current", "retained", "utility"):
            ci = interval([average("selector", metric, [s])-average(p, metric, [s]) for s in worlds])
            if any(not isclose(a, 100*b, abs_tol=1e-8) for a, b in
                   zip(ci, data["comparisons"][p][metric], strict=True)):
                raise ValueError("Paired contrast mismatch")
            contrasts[p][metric] = ci
    for p in policies:
        for metric in ("current", "retained", "utility"):
            if not isclose(average(p, metric), data["combined"][p][metric], abs_tol=1e-10):
                raise ValueError("Aggregate mismatch")
    floor = min(average("selector", "retained", conditions=[k]) for k in combos)
    gates = dict(channel=contrasts["channel"]["utility"][1] > 0,
                 threshold=contrasts["threshold"]["utility"][1] > 0,
                 retention=floor >= .9, adaptation=contrasts["freeze"]["current"][0] > 0)
    passed = all(gates.values())
    if data["passed"] is not passed:
        raise ValueError("Scientific decision mismatch")
    same = all(lock["choices"][f"{s}-{k}"]["threshold"] == "channel"
               for s in worlds for k in combos)
    peak = max(v["total"] for row in data["development"]+data["test"]
               for v in row["results"].values()) + lock["scalars"]
    if peak > 1_100_000:
        raise ValueError("Neural capacity exceeded")
    brief = (f"H4-P03 criteria {'met' if passed else 'missed'}. "
             f"Changed {average('selector', 'current'):.2%}, return {average('selector', 'retained'):.2%}, "
             f"utility {average('selector', 'utility'):.2%}. "
             f"{len(misses)} combined episodes below 90% return.")
    lines = ["# H4-P03 verification", "", brief, "",
             "Development seeds 401–410. Evaluation seeds 501–510. Peak neural scalars "
             f"{peak:,}. Lowest combined condition mean on return {floor:.2%}.",
             "", "## Four held-out combinations", "",
             "| Strategy | Changed | Return | Utility |", "|---|---:|---:|---:|"]
    for p, x in data["combined"].items():
        lines.append(f"| {p} | {x['current']:.2%} | {x['retained']:.2%} | {x['utility']:.2%} |")
    lines += ["", "**Legend.** Strategy identifies the update policy. Hindsight uses final outcomes. "
              "Changed and Return are accuracy under disruption and after restoring the original environment "
              "with adapted weights. Utility weights these 75% and 25% and deducts two percentage points "
              "per active episode. Each column averages 40 episodes of 24 cases each.", "",
              "## Selector by condition", "", "| Change | Decisions | Changed | Return |", "|---|---|---:|---:|"]
    for k in kinds:
        choices = ", ".join(f"{n} {a}" for a, n in counts[k].items())
        lines.append(f"| {k} | {choices} | {average('selector','current',conditions=[k]):.2%} "
                     f"| {average('selector','retained',conditions=[k]):.2%} |")
    lines += ["", "**Legend.** Change denotes clean, input swaps (I), altered action dynamics (D), "
              "reduced capacity (C) or their combinations. Decisions counts the ten choices. Changed and "
              "Return give accuracy on 240 predictions per row under that change and after it ends, "
              "keeping the adapted weights.", "", "## Review flags and paired evidence", ""]
    for p in policies[1:]:
        delta, low, high = contrasts[p]["utility"]
        lines.append(f"- Selector minus {p} utility in percentage points, {delta:+.2f} "
                     f"(paired 95% t interval {low:+.2f} to {high:+.2f} across ten worlds).")
    if same:
        lines.append("- Threshold and channel chose identical actions on all primary episodes.")
    if misses:
        lines.append("- Below 90% return in individual episodes (the gate uses condition means) — "
                     + ", ".join(misses))
    return dict(brief=brief, passed=passed, gates=gates, contrasts_pp=contrasts,
                identical_controls=same, below_floor=misses, peak_scalars=peak,
                decisions=counts, combined=data["combined"]), "\n".join(lines)+"\n"
