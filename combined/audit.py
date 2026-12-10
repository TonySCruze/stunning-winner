"""Audit the preserved archive against local evidence and summarize resource use."""
from collections import Counter
from pathlib import Path
import sys

from adaptation.fit import filehash
from .prepare import ARMS, DEV, TEST, SINGLE, COMBO
from .study import read, records, LOCK


def audit(folder, archive):
    lock = read(LOCK)
    parents = {}
    for seeds, phase in ((DEV, "development"), (TEST, "test")):
        rows = records(folder, seeds)
        if rows != archive[phase]:
            raise ValueError(f"{phase} archive mismatch")
        for row in rows:
            m = row["meta"]
            s, k = m["seed"], m["kind"]
            path = (Path("runs/P02") if s in DEV else folder)/f"{s}-fixed.pt"
            if s not in parents:
                parents[s] = filehash(path), path.stat().st_size, row["pretrain_seconds"]
            if parents[s][0] != m["parent"] or (s in DEV and k in COMBO):
                raise ValueError("Cohort or hash mismatch")
            for arm, result in row["results"].items():
                n = 120 if s in DEV else 24
                if result["n"] != n or result["total"] + lock["scalars"] > 1_100_000:
                    raise ValueError("Size or split mismatch")
                expected = (3*result["current"]+result["retained"])/(4*n)-.02*(arm != "freeze")
                if expected != result["utility"]:
                    raise ValueError("Utility mismatch")
            if set(row["results"]) != set(ARMS):
                raise ValueError("Missing arm")
        print(phase, len(rows), "fit seconds", sum(v["seconds"] for row in rows
              for v in row["results"].values()), "probe seconds", sum(r["probe_seconds"] for r in rows))
    print("Parent bytes", sum(v[1] for v in parents.values()),
          "new parent seconds", sum(parents[s][2] for s in TEST))
    print("Selected seconds", sum(next(iter(r["results"].values()))["seconds"] for r in rows))
    for k in SINGLE + COMBO:
        choices = [lock["choices"][f"{s}-{k}"] for s in TEST]
        print(k, Counter(d["action"] for d in choices),
              Counter(d["threshold"] for d in choices))
        if "C" not in k:
            # Compare changed and clean answers at identical observed inputs.
            from .evaluate import cases
            conflicts = 0
            for s in TEST:
                observed, y, clean, old = cases(s, k)
                original = dict(zip(map(tuple, clean.tolist()), old.tolist()))
                conflicts += sum(original[tuple(x)] != t for x, t in zip(observed.tolist(), y.tolist()))
            print("Conflicts", conflicts, "of 240")
    print("Verified", len(parents), "parent hashes")


if __name__ == "__main__":
    audit(Path(sys.argv[1]), read(Path(sys.argv[2])))
