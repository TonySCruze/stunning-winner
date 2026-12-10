"""Check every prediction against the direct simulator, independent of matrix scoring."""
import sys
from pathlib import Path
from combined.study import read
from combined.task import setup
from evomind.world import world
from .prepare import DEV, TEST, LOCK, parent
from .study import roster
from .choose import choose
from .score import ARMS, analyze


def require(ok):
    if not ok:
        raise ValueError("P04 evidence mismatch")


def audit(root, data):
    require(choose(data["dev"]) == read(LOCK))
    require(analyze(data["test"]) == {k: data[k] for k in ("passed", "conditions")})
    for label, seeds in (("dev", DEV), ("test", TEST)):
        for row, (s, k, r) in zip(data[label], [(s, k, r) for s in seeds for k, r in roster(s)], strict=True):
            _, digest, seconds, size = parent(root, s)
            require(row["meta"] == dict(seed=s, kind=k, rate=r, parent=digest,
                                        parent_seconds=seconds, parent_bytes=size))
            obs, moves, _ = setup(s, k)
            original = world(s)
            lookup = {(int(obs[x]), a, b): int(moves[b, moves[a, x]])
                      for a in (5, 6) for b in range(1, 7) for x in range(12)
                      if (a+b == 7) == (label == "test")}
            pairs = [(lookup[x, a, b], original[b][original[a][x]])
                     for x, a, b in sorted(lookup, key=lambda t: (t[1], t[2], t[0]))]
            require(set(row["results"]) == (set(ARMS) if label == "test" else {"genuine"}))
            for arm, v in row["results"].items():
                c, o = set(), set()
                for i, ((y, old), p, q) in enumerate(zip(pairs, v["current"], v["returned"], strict=True)):
                    require(p in range(12) and q in range(12))
                    if p == y:
                        c.add(i)
                    if q == old:
                        o.add(i)
                f = {i for i, (a, b) in enumerate(pairs) if a != b}
                require([v[t] for t in ("n", "conflicts", "changed", "retained", "learned", "both")] ==
                        list(map(len, (pairs, f, c, o, c & f, c & o & f))))


if __name__ == "__main__":
    audit(Path(sys.argv[1]), read(Path(sys.argv[2])))
    print("All parents, decisions, direct labels and counts verified.")
