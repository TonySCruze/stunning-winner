"""Bind the complete development evidence without looking at test data."""
import hashlib
import json
from pathlib import Path
import sys
from combined.study import write
from .config import ARMS, DEV, SPLIT_SEED, STEPS
from .study import records


def choose(rows):
    expected = [(seed, arm) for seed in DEV for arm in ARMS]
    for row, (seed, arm) in zip(rows, expected, strict=True):
        if (row['meta']['seed'], row['meta']['arm'], row['meta']['phase']) != (seed, arm, 'dev'):
            raise ValueError('Invalid development roster')
        if len(row['stages']) != 4:
            raise ValueError('Missing development stages')
    data = json.dumps(rows, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    return dict(split_seed=SPLIT_SEED, steps=STEPS, rate=1e-5,
                development_sha256=hashlib.sha256(data).hexdigest())


if __name__ == '__main__':
    write(Path(sys.argv[2]), choose(records(Path(sys.argv[1]), 'dev')))
