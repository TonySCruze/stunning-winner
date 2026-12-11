"""Validate recorded outcomes and split provenance with direct simulation."""
import hashlib
import math
import sys
from pathlib import Path

import torch

from combined.study import read
from combined.task import setup, trials
from evomind.world import world

from .choose import choose
from .config import (ADAPTOR, ADAPTOR_SCALARS, ARMS, BATCH, DEV, DEV_STRATA, LOCK,
                     PARENT_SCALARS, RATES, READOUT_SCALARS, REPLAY, STEPS, TEST,
                     TEST_STRATA, TOTAL_SCALARS)
from .prepare import parent
from .score import analyze
from .task import update_digest


def require(condition, message):
    if not condition:
        raise ValueError(f'H4-P06 audit failed: {message}')


def direct_cases(seed, stratum):
    obs, changed, _ = setup(seed, 'ID')
    original, inverse = world(seed), obs.argsort().tolist()
    if stratum == 'acquisition':
        pairs = [(a, b) for a in range(1, 5) for b in range(1, 7) if a+b != 7]
    elif stratum == 'familiar':
        pairs = [(5, 1), (6, 2)]
    elif stratum == 'novel':
        pairs = [(5, 2), (6, 1)]
    else:
        raise ValueError(stratum)
    inputs = [(x, a, b) for a, b in pairs for x in range(12)]
    current = [int(changed[b, changed[a, inverse[x]]]) for x, a, b in inputs]
    old = [original[b][original[a][x]] for x, a, b in inputs]
    return inputs, current, old


def traces(seed):
    _, stimuli = trials(seed, 'ID')
    ordered, changed, _ = direct_cases(seed, 'acquisition')
    answers = dict(zip(ordered, changed, strict=True))
    exact = [(inputs, torch.tensor([answers[tuple(row)] for row in inputs.tolist()]))
             for inputs, _, _ in stimuli]
    for (_, target), (_, group, bit) in zip(exact, stimuli, strict=True):
        require(torch.equal(group.gather(1, target[:, None]), bit), 'P05 bit differs from exact outcome')
    verify = {}
    for arm in ARMS:
        batches = stimuli if arm == 'binary-combined' else exact
        columns = tuple(torch.cat(parts) for parts in zip(*batches, strict=True))
        generator = torch.Generator().manual_seed(260000 + seed)
        online, followup = hashlib.sha256(), hashlib.sha256()
        for i, batch in enumerate(batches):
            past = i*BATCH
            ids = (torch.randint(past, (BATCH,), generator=generator) if past and arm in REPLAY
                   else torch.empty(0, dtype=torch.long))
            replay = tuple(column[ids] for column in columns) if ids.numel() else batch
            update_digest(online, batch)
            update_digest(followup, (*replay, ids))
        payload = sum(column.numel() * column.element_size() for column in columns)
        verify[arm] = dict(online_sha256=online.hexdigest(), followup_sha256=followup.hexdigest(),
                           replay_buffer_bytes=payload+len(columns[0])*8 if arm in REPLAY else 0)
    return set(map(tuple, columns[0].tolist())), verify


def check_counts(item, target, old):
    current, returned = item['current'], item['returned']
    require(len(current) == len(returned) == len(target), 'prediction length')
    require(all(type(i) is int and 0 <= i < 12 for i in current + returned), 'invalid prediction')
    conflicts = {i for i, (c, o) in enumerate(zip(target, old, strict=True)) if c != o}
    correct = {i for i, (c, t) in enumerate(zip(current, target, strict=True)) if c == t}
    retained = {i for i, (r, o) in enumerate(zip(returned, old, strict=True)) if r == o}
    require(item['counts'] == dict(n=len(target), conflicts=len(conflicts), changed=len(correct),
                                   retained=len(retained), learned=len(correct & conflicts),
                                   both=len(correct & conflicts & retained)), 'incorrect counts')


def audit(root, data):
    torch.set_num_threads(2)
    lock = read(LOCK)
    require(choose(data['dev']) == lock, 'development lock mismatch')
    analyzed = analyze(data['test'])
    require(all(data[key] == value for key, value in analyzed.items()), 'rescore mismatch')
    for key, seeds, rates, strata in (('dev', DEV, RATES, DEV_STRATA),
                                      ('test', TEST, (lock['rate'],), TEST_STRATA)):
        roster = [(seed, rate) for seed in seeds for rate in rates]
        for row, (seed, rate) in zip(data[key], roster, strict=True):
            _, parent_info = parent(root, seed)
            require(row['meta'] == dict(seed=seed, rate=rate, **parent_info), 'parent or roster mismatch')
            exposed, trace = traces(seed)
            expected = {name: direct_cases(seed, name) for name in strata}
            for name, (cases, _, _) in expected.items():
                if name == 'acquisition':
                    require(exposed <= set(cases), 'adaptation outside acquisition')
                else:
                    require(exposed.isdisjoint(cases), 'adaptation overlaps holdout')
            original = row['arms']['freeze']
            require(set(row['arms']) == {*ARMS, 'freeze'}, 'arm roster mismatch')
            for arm, result in row['arms'].items():
                require(set(result['strata']) == set(expected), 'stratum mismatch')
                if arm in ARMS:
                    active = READOUT_SCALARS + (ADAPTOR_SCALARS if arm in ADAPTOR else 0)
                    require((result['resident'], result['trainable'], result['updates'], result['new_trials'],
                             result['distinct_exposed']) ==
                            (TOTAL_SCALARS, active, 2*STEPS, STEPS*BATCH, len(exposed)), 'fit budget')
                    require(result['seconds'] >= 0 and math.isfinite(result['seconds']), 'timing')
                    require(all(result[k] == v for k, v in trace[arm].items()), 'feedback/replay provenance')
                else:
                    require((result['resident'], result['trainable'], result['updates'], result['new_trials'],
                             result['replay_buffer_bytes']) == (PARENT_SCALARS, 0, 0, 0, 0), 'frozen budget')
                for name, (_, target, old) in expected.items():
                    item = result['strata'][name]
                    require(item['returned'] == original['strata'][name]['returned'], 'return mismatch')
                    check_counts(item, target, old)


if __name__ == '__main__':
    root, path = map(Path, sys.argv[1:])
    audit(root, read(path))
    print('Verified parents, split isolation, feedback and replay provenance, and direct outcome counts.')
