from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import sys
from adaptation.fit import load_parent
from combined.study import read, write
from internal.fit import fit

DEV = range(601, 611)
TEST = range(701, 711)
RATES = (.001, .01)
LOCK = Path('research/H4-P05-choices.json')

def parent(root, seed):
    if seed in DEV:
        folder = Path('runs/P04')
    elif seed in TEST:
        folder = root
    else:
        raise ValueError('Invalid seed')
    if seed in DEV:
        archive = Path('research/H4-P04.json')
        if hashlib.sha256(archive.read_bytes()).hexdigest() != 'e5dbc4c8c8154eb3f0422123f2826f0dec259e540c0d7d2d931a96ca732b1847':
            raise ValueError('P04 archive fingerprint changed')
        rows = [x for x in read(archive)['test']
                if x['meta']['seed'] == seed and x['meta']['kind'] == 'ID']
        if len(rows) != 1:
            raise ValueError('Invalid archived development parent roster')
        expected = rows[0]['meta']['parent']
    else:
        expected = read(folder / 'parents.json')[str(seed)]
    model, digest, seconds = load_parent(folder, seed)
    if digest != expected:
        raise ValueError('Changed parent checkpoint')
    return model, digest, seconds, (folder / f'{seed}-fixed.pt').stat().st_size

if __name__ == '__main__':
    root = Path(sys.argv[1])
    with ProcessPoolExecutor(max_workers=2) as pool:
        for job in pool.map(fit, [(root, s, 'fixed') for s in TEST]):
            print(job, flush=True)
    write(root/'parents.json', {str(s): load_parent(root, s)[1] for s in TEST})
