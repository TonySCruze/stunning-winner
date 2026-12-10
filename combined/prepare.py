"""H4-P03 cohorts and parent preparation."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

from internal.fit import fit

DEV = range(401, 411)
TEST = range(501, 511)
SINGLE = ("clean", "I", "D", "C")
COMBO = ("ID", "IC", "DC", "IDC")
ARMS = ("freeze", "channel", "location", "action", "block", "full")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        for job in pool.map(fit, [(folder, seed, "fixed") for seed in TEST]):
            print(job, flush=True)
