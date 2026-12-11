"""Run isolated fits; exact replay of every recorded fit and prediction."""
import hashlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import torch
from combined.study import read, write
from combined.task import trials
from contextual.task import Routes, train
from plasticity.study import settings
from plasticity.task import Episode
from .prepare import DEV, TEST, LOCK, RATES, parent
from .evaluate import STRATA, cases, predict, counts

def run(seed, source, rate):
    link, batches = trials(seed, 'ID')
    seen = {tuple(row) for inputs, _, _ in batches for row in inputs.tolist()}
    acquisition = set(map(tuple, cases(seed, 'acquisition')[0].tolist()))
    if not seen <= acquisition or any(a >= 5 or a + b == 7 for _, a, b in seen):
        raise ValueError('Adaptation data outside acquisition set')
    start = time.perf_counter()
    net = Routes(seed, source, link)
    train(net, batches, rate)
    seconds = time.perf_counter() - start
    if any(not torch.equal(v, net.state_dict()[k]) for k, v in source.items()):
        raise ValueError('Parent path changed')
    h = hashlib.sha256()
    for p in net.parameters():
        h.update(p.detach().contiguous().numpy().tobytes())
    result = dict(seconds=seconds, sha256=h.hexdigest(), total=net.count,
                  active=sum(p.numel() for p in net.parameters() if p.requires_grad),
                  distinct_exposed=len(seen), strata={})
    frozen_net = Episode(seed, source, link, 'freeze').eval()
    result['freeze_total'] = frozen_net.count
    result['freeze_active'] = sum(p.numel() for p in frozen_net.parameters() if p.requires_grad)
    for stratum in (('acquisition',) if seed in DEV else STRATA):
        inputs, y, old = cases(seed, stratum)
        changed = predict(net.eval(), inputs)
        frozen = predict(frozen_net, inputs)
        net.link = (torch.arange(16), torch.arange(16), torch.ones(16))
        returned = predict(net, inputs, False)
        if frozen != returned:
            raise ValueError('Return differs from frozen parent')
        result['strata'][stratum] = dict(changed=changed, frozen=frozen, returned=returned,
                                         adapted_counts=counts(changed, returned, y, old),
                                         freeze_counts=counts(frozen, returned, y, old))
    return result

def roster(seed):
    if seed in DEV:
        return list(RATES)
    if seed not in TEST:
        raise ValueError(seed)
    rate = read(LOCK)['rate']
    if rate not in RATES:
        raise ValueError(rate)
    return [rate]

def records(root, seeds):
    return [read(root/f'{s}-ID-{r}.json') for s in seeds for r in roster(s)]

def worker(job):
    root, seed, phase = job
    settings()
    source, digest, seconds, size = parent(root, seed)
    for rate in roster(seed):
        path = root/f'{seed}-ID-{rate}.json'
        meta = dict(seed=seed, kind='ID', rate=rate, parent=digest, parent_seconds=seconds, parent_bytes=size)
        if path.exists() or phase == 'verify':
            old = read(path)
            if old['meta'] != meta:
                raise ValueError('Stale episode')
            if phase != 'verify':
                continue
        result = run(seed, source, rate)
        if phase == 'verify':
            result['seconds'] = old['result']['seconds']
            if result != old['result']:
                raise ValueError(f'Replay mismatch {path}')
        else:
            write(path, dict(meta=meta, result=result))
    return seed

if __name__ == '__main__':
    root, phase = Path(sys.argv[1]), sys.argv[2]
    seeds = {'dev': DEV, 'test': TEST, 'verify': [*DEV, *TEST]}[phase]
    with ProcessPoolExecutor(max_workers=2) as pool:
        for s in pool.map(worker, [(root, s, phase) for s in seeds]):
            print(phase, s, flush=True)
