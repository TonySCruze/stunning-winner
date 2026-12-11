"""Select one common rate from combined-arm familiar development performance."""
import hashlib
import json
import sys
from pathlib import Path

from combined.study import write

from .config import ARMS, DEV, DEV_STRATA, RATES
from .study import records


def choose(rows):
    totals = {str(rate): 0 for rate in RATES}
    roster = [(seed, rate) for seed in DEV for rate in RATES]
    for row, (seed, rate) in zip(rows, roster, strict=True):
        meta, arms = row['meta'], row['arms']
        if (meta['seed'], meta['rate']) != (seed, rate) or set(arms) != {*ARMS, 'freeze'}:
            raise ValueError('Invalid H4-P06 development roster')
        for result in arms.values():
            if set(result['strata']) != set(DEV_STRATA):
                raise ValueError('Development record contains an unexpected stratum')
            scored = result['strata']['familiar']['counts']
            if scored['n'] != 24 or not 0 <= scored['changed'] <= 24:
                raise ValueError('Invalid H4-P06 development counts')
        totals[str(rate)] += arms['combined']['strata']['familiar']['counts']['changed']
    winner = max(RATES, key=lambda rate: totals[str(rate)])
    evidence = json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return dict(rate=winner, correct=totals, cases=24*len(DEV),
                development_sha256=hashlib.sha256(evidence.encode('utf8')).hexdigest())


if __name__ == '__main__':
    root, path = map(Path, sys.argv[1:])
    write(path, choose(records(root, DEV)))
