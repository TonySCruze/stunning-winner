"""Use the original I01 fixed-arm fitter with new explicit seeds."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from internal.fit import fit

WORLDS = list(range(301, 311))


def prepare(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        for item in pool.map(fit, [(folder, s, "fixed") for s in WORLDS]):
            print("Pretrained", item, flush=True)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
