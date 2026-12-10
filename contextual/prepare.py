"""Fresh fixed parents. No adaptation or held-out evaluation."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

from adaptation.fit import load_parent
from combined.study import read, write
from internal.fit import fit

DEV = range(501, 511)
TEST = range(601, 611)
RATES = (.001, .01)
LOCK = Path("research/H4-P04-choices.json")


def parent(root, seed):
    if seed in DEV:
        folder = Path("runs/P03")
        expected = read(Path("research/H4-P03-choices.json"))["choices"][f"{seed}-ID"]["parent"]
    elif seed in TEST:
        folder = root
        expected = read(root/"parents.json")[str(seed)]
    else:
        raise ValueError(seed)
    model, digest, seconds = load_parent(folder, seed)
    if digest != expected:
        raise ValueError("Changed parent")
    return model, digest, seconds, (folder/f"{seed}-fixed.pt").stat().st_size


if __name__ == "__main__":
    root = Path(sys.argv[1])
    with ProcessPoolExecutor(max_workers=2) as pool:
        for job in pool.map(fit, [(root, s, "fixed") for s in TEST]):
            print(job, flush=True)
    write(root/"parents.json", {str(s): load_parent(root, s)[1] for s in TEST})
