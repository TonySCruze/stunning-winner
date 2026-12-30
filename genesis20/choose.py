from pathlib import Path
import sys
import math
from autoresearch.runner import read, save, digest
from genesis19.world import training
from .prepare import meta
from .model import TRAIN


def choose(root):
    m = meta()
    assert m == read(root / "meta.json")
    d = read(root / "training.json")
    assert set(d) == set(TRAIN)
    hashes = {}
    for arm in TRAIN:
        r = d[arm]
        assert len(r["history"]) == len(training())
        assert all(math.isfinite(x["gradient"]) for x in r["history"])
        p = root / (arm + ".pt")
        assert digest(p) == r["sha"]
        hashes[p.name] = r["sha"]
    return dict(**m, hashes=hashes, training=digest(root / "training.json"))


if __name__ == "__main__":
    save(Path(sys.argv[2]), choose(Path(sys.argv[1])))
