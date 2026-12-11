"""Check archived parents and prepare fresh I01 parents without test evaluation."""
import hashlib
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from adaptation.fit import load_parent
from autoresearch.budget import require_managed_run
from combined.study import read, write
from internal.fit import fit

from .config import DEV, TEST


P05 = Path('research/H4-P05.json')
P05_HASH = 'ab1390b1e251db7e17438e9011b27b78d1db69e37a5812d5e038b6d3faae9f48'


def parent(root, seed):
    if seed in DEV:
        if hashlib.sha256(P05.read_bytes()).hexdigest() != P05_HASH:
            raise ValueError('P05 archive fingerprint changed')
        folder = Path('runs/P05')
        matches = [row['meta'] for row in read(P05)['test'] if row['meta']['seed'] == seed]
        if len(matches) != 1 or matches[0]['kind'] != 'ID':
            raise ValueError('Invalid P05 parent roster')
        expected = matches[0]['parent']
    elif seed in TEST:
        folder = root
        expected = read(root/'parents.json')[str(seed)]
    else:
        raise ValueError(f'Invalid parent seed {seed}')
    state, digest, seconds = load_parent(folder, seed)
    if digest != expected:
        raise ValueError(f'Changed parent checkpoint for {seed}')
    return state, dict(parent=digest, parent_seconds=seconds,
                       parent_bytes=(folder/f'{seed}-fixed.pt').stat().st_size)


def prepare(root):
    for seed in DEV:
        parent(root, seed)
    receipt = root/'parents.json'
    if receipt.exists():
        for seed in TEST:
            parent(root, seed)
        return
    with ProcessPoolExecutor(max_workers=2) as pool:
        for result in pool.map(fit, [(root, seed, 'fixed') for seed in TEST]):
            print('Prepared', result, flush=True)
    write(receipt, {str(seed): load_parent(root, seed)[1] for seed in TEST})


if __name__ == '__main__':
    require_managed_run()
    prepare(Path(sys.argv[1]))
