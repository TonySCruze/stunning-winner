"""Fit the fixed roster and replay every locked test fit."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import torch

from acquisition.evaluate import cases
from autoresearch.budget import require_managed_run
from combined.study import read, write
from combined.task import setup
from contextual.evaluate import counts, predict
from plasticity.study import settings
from plasticity.task import Episode, change

from .config import ARMS, DEV, DEV_STRATA, LOCK, RATES, TEST, TEST_STRATA
from .prepare import parent
from .task import Model, adapt


def locked_rate():
    from autoresearch.runner import committed, digest

    committed(LOCK)
    receipt = read(Path('runs/P06/development.json'))
    if receipt['decisions'] != digest(LOCK):
        raise ValueError('Committed choice differs from the development receipt')
    rate = read(LOCK)['rate']
    if rate not in RATES:
        raise ValueError('Invalid locked rate')
    return rate


def path_for(root, seed, rate):
    return root/f'{seed}-ID-{rate}.json'


def records(root, seeds, rate=None):
    return [read(path_for(root, seed, candidate)) for seed in seeds
            for candidate in (RATES if rate is None else (rate,))]


def fit_world(seed, source, rate):
    _, _, link = setup(seed, 'ID')
    original_link = change(seed, 'unchanged')[0]
    original = Episode(seed, source, original_link, 'freeze').eval()
    frozen = Episode(seed, source, link, 'freeze').eval()
    sets = DEV_STRATA if seed in DEV else TEST_STRATA
    evaluation = {name: cases(seed, name) for name in sets}
    old_predictions = {name: predict(original, inputs) for name, (inputs, _, _) in evaluation.items()}

    def score(net, adaptive):
        strata = {}
        for name, (inputs, target, old_target) in evaluation.items():
            current = predict(net, inputs)
            if adaptive:
                net.link = original_link
                returned = predict(net, inputs, False)
                net.link = link
            else:
                returned = old_predictions[name]
            if returned != old_predictions[name]:
                raise ValueError(f'Original path prediction changed in {seed} {name}')
            strata[name] = dict(current=current, returned=returned,
                                counts=counts(current, returned, target, old_target))
        return strata

    arms = {'freeze': dict(resident=frozen.count, trainable=0, updates=0, new_trials=0,
                           replay_buffer_bytes=0, strata=score(frozen, False))}
    for arm in ARMS:
        net = Model(seed, source, link, arm)
        result = adapt(net, seed, arm, rate)
        state = net.state_dict()
        if any(not torch.equal(weight, state[name]) for name, weight in source.items()):
            raise ValueError(f'Original parameters changed in {seed} {arm}')
        result['strata'] = score(net.eval(), True)
        arms[arm] = result
    return arms


def worker(job):
    root, seed, rates, phase = job
    settings()
    source, parent_info = parent(root, seed)
    for rate in rates:
        path = path_for(root, seed, rate)
        meta = dict(seed=seed, rate=rate, **parent_info)
        if path.exists() or phase == 'verify':
            old = read(path)
            if old['meta'] != meta or set(old['arms']) != {*ARMS, 'freeze'}:
                raise ValueError(f'Stale H4-P06 record in {path}')
            if phase != 'verify':
                continue
        arms = fit_world(seed, source, rate)
        if phase == 'verify':
            for arm in ARMS:
                arms[arm]['seconds'] = old['arms'][arm]['seconds']
            if arms != old['arms']:
                raise ValueError(f'H4-P06 replay mismatch at {path}')
        else:
            write(path, dict(meta=meta, arms=arms))
    return seed


def main(root, phase):
    if phase == 'dev':
        seeds, rates = DEV, RATES
    elif phase in ('test', 'verify'):
        seeds, rates = TEST, (locked_rate(),)
    else:
        raise ValueError(f'Invalid H4-P06 phase {phase}')
    with ProcessPoolExecutor(max_workers=2) as pool:
        for seed in pool.map(worker, [(root, seed, rates, phase) for seed in seeds]):
            print(phase, seed, flush=True)


if __name__ == '__main__':
    require_managed_run()
    main(Path(sys.argv[1]), sys.argv[2])
