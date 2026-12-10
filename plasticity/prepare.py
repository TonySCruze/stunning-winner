import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from internal.fit import fit

DEV = list(range(301, 311))
TEST = list(range(401, 411))

if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        for job in pool.map(fit, [(folder, seed, "fixed") for seed in TEST]):
            print("Parent", job, flush=True)
