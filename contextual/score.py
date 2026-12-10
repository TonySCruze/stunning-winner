import sys
from pathlib import Path
from statistics import mean, stdev
from combined.study import write
from .prepare import DEV, TEST
from .study import records

ARMS = ("genuine", "sham", "freeze", "rule")
METRICS = dict(both="conflicts", learned="conflicts", changed="n", retained="n")


def interval(ds):
    center = mean(ds)
    margin = 2.2621571628540993 * stdev(ds) / len(ds)**.5
    return [center, center-margin, center+margin]


def analyze(rows):
    report = {}
    for kind in ("ID", "IDC"):
        scores = [row["results"] for row in rows if row["meta"]["kind"] == kind]
        means = {arm: {k: mean(x[arm][k]/x[arm][d] for x in scores)
                       for k, d in METRICS.items()} for arm in ARMS}
        paired = {arm: interval([(x["genuine"][metric]-x[arm][metric])/x[arm]["conflicts"]
                                 for x in scores])
                  for arm, metric in (("sham", "both"), ("rule", "both"), ("freeze", "learned"))}
        report[kind] = dict(means=means, paired=paired)
    primary = report["ID"]
    g = primary["means"]["genuine"]
    passed = (g["both"] >= .5 and g["retained"] >= .9 and
              all(v[1] > 0 for v in primary["paired"].values()) and
              all(r["results"]["genuine"]["returned"] == r["results"]["freeze"]["returned"]
                  for r in rows if r["meta"]["kind"] == "ID"))
    return dict(passed=passed, conditions=report)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    test = records(root, TEST)
    write(Path(sys.argv[2]), dict(dev=records(root, DEV), test=test, **analyze(test)))
