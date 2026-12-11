"""Deterministic task families and protected example assignment.

The evaluation set is disjoint at the underlying number level, across tasks.
Labels are generated from public task definitions rather than model output.
"""
import hashlib
import json
import random

TASKS = ('even', 'multiple_of_three', 'greater_than_436')
SPLITS = ('experience', 'development', 'test')
SIZES = (56, 8, 8)


def answer(task, number):
    if task == 'even':
        return ' yes' if number % 2 == 0 else ' no'
    if task == 'multiple_of_three':
        return ' yes' if number % 3 == 0 else ' no'
    if task == 'greater_than_436':
        return ' yes' if number > 436 else ' no'
    raise ValueError('Unknown task')


def question(task, number):
    if task == 'even':
        return f'Is {number} an even number? Start your reply with yes or no.'
    if task == 'multiple_of_three':
        return f'Is {number} divisible by three? Start your reply with yes or no.'
    if task == 'greater_than_436':
        return f'Is {number} greater than 436? Start your reply with yes or no.'
    raise ValueError('Unknown task')


def dataset(seed):
    numbers = list(range(401, 473))
    random.Random(seed).shuffle(numbers)
    partitions = {}
    start = 0
    for split, size in zip(SPLITS, SIZES, strict=True):
        partitions[split] = numbers[start:start + size]
        start += size
    rows = {split: {task: [dict(number=n, prompt=question(task, n), target=answer(task, n))
                           for n in values] for task in TASKS}
            for split, values in partitions.items()}
    validate(rows)
    return rows


def validate(rows):
    if set(rows) != set(SPLITS):
        raise ValueError('Unexpected split')
    sets = {}
    for split, size in zip(SPLITS, SIZES, strict=True):
        if set(rows[split]) != set(TASKS):
            raise ValueError('Unexpected task')
        for task in TASKS:
            cases = rows[split][task]
            if len(cases) != size or len({r['number'] for r in cases}) != size:
                raise ValueError('Invalid number roster')
            if {r['target'] for r in cases} != {' yes', ' no'}:
                raise ValueError('Both classes required')
            if any(r != dict(number=r['number'], prompt=question(task, r['number']),
                             target=answer(task, r['number'])) for r in cases):
                raise ValueError('Invalid row or label')
        roster = {r['number'] for r in rows[split][TASKS[0]]}
        if any({r['number'] for r in rows[split][task]} != roster for task in TASKS):
            raise ValueError('Split number sets differ across tasks')
        sets[split] = roster
    if any(sets[a] & sets[b] for i, a in enumerate(SPLITS) for b in SPLITS[i+1:]):
        raise ValueError('Protected split overlap')


def fingerprint(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
