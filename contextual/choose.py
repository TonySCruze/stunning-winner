"""Select a single learning rate without loading any test episodes."""
import sys
from pathlib import Path
from combined.study import write
from .prepare import DEV, RATES
from .study import records


def choose(rows):
    totals = {str(r): 0 for r in RATES}
    for row, (s, r) in zip(rows, [(s, r) for s in DEV for r in RATES], strict=True):
        m = row["meta"]
        result = row["results"]["genuine"]
        if (m["seed"], m["kind"], m["rate"], result["n"]) != (s, "ID", r, 120):
            raise ValueError("Invalid development roster")
        totals[str(r)] += result["changed"]
    return dict(rate=max(RATES, key=lambda r: totals[str(r)]), correct=totals, cases=1200)


if __name__ == "__main__":
    write(Path(sys.argv[2]), choose(records(Path(sys.argv[1]), DEV)))
