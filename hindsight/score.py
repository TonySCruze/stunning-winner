"""Score the preregistered equal-world primary contrasts and secondary diagnostics."""
import sys
from pathlib import Path
from statistics import mean

from acquisition.score import interval
from combined.study import write

from .config import ARMS, DEV, TEST, TEST_STRATA
from .study import locked_rate, records


COMPARATORS = (*ARMS, 'freeze')
CONTRASTS = ('adaptor-only', 'hindsight-only', 'neither', 'binary-combined', 'freeze')
CASE_COUNTS = dict(acquisition=240, familiar=24, novel=24)


def conditional_accuracy(group, conflicts, both=False):
    if conflicts:
        hits = [c['both' if both else 'learned'] for c in group]
    else:
        hits = [c['changed'] - c['learned'] for c in group]
    sizes = [c['conflicts'] if conflicts else c['n'] - c['conflicts'] for c in group]
    valid = [hit/size for hit, size in zip(hits, sizes, strict=True) if size]
    return mean(valid) if valid else None


def analyze(rows):
    counts = {name: {arm: [] for arm in COMPARATORS} for name in TEST_STRATA}
    for row, seed in zip(rows, TEST, strict=True):
        arms = row['arms']
        if row['meta']['seed'] != seed or set(arms) != set(COMPARATORS):
            raise ValueError('Invalid H4-P06 test roster')
        if any(set(result['strata']) != set(TEST_STRATA) for result in arms.values()):
            raise ValueError('Invalid H4-P06 test strata')
        for name, by_arm in counts.items():
            original = arms['freeze']['strata'][name]['returned']
            for arm, values in by_arm.items():
                item = arms[arm]['strata'][name]
                if item['returned'] != original or item['counts']['n'] != CASE_COUNTS[name]:
                    raise ValueError('Invalid H4-P06 original-route or case counts')
                values.append(item['counts'])

    strata = {
        name: {arm: dict(changed=mean(c['changed']/c['n'] for c in group),
                         changed_conflict=conditional_accuracy(group, conflicts=True),
                         changed_unchanged=conditional_accuracy(group, conflicts=False),
                         both_conflict=conditional_accuracy(group, conflicts=True, both=True),
                         retained=mean(c['retained']/c['n'] for c in group))
               for arm, group in by_arm.items()}
        for name, by_arm in counts.items()
    }
    novel = counts['novel']
    differences = {arm: [a['changed']-b['changed'] for a, b in zip(novel['combined'], novel[arm], strict=True)]
                   for arm in CONTRASTS}
    contrasts = {arm: interval([value/24 for value in ds]) for arm, ds in differences.items()}
    contrasts['interaction'] = interval([
        (adaptor_delta - (hindsight['changed'] - neither['changed']))/24
        for adaptor_delta, hindsight, neither in zip(differences['adaptor-only'], novel['hindsight-only'],
                                                    novel['neither'], strict=True)
    ])
    gates = dict(adaptor_only=contrasts['adaptor-only'][1] > 0,
                 hindsight_only=contrasts['hindsight-only'][1] > 0,
                 neither=sum(differences['neither']) >= 12,
                 freeze=sum(differences['freeze']) > 0,
                 return_accuracy=sum(c['retained'] for c in novel['combined']) >= 216)
    oracle_worlds = []
    for index, seed in enumerate(TEST):
        arm = max(COMPARATORS, key=lambda name: novel[name][index]['changed'])
        oracle_worlds.append(dict(seed=seed, arm=arm, correct=novel[arm][index]['changed']))
    oracle = dict(worlds=oracle_worlds, changed=mean(row['correct']/24 for row in oracle_worlds))
    return dict(strata=strata, contrasts=contrasts, oracle=oracle, gates=gates, passed=all(gates.values()))


if __name__ == '__main__':
    root, path = map(Path, sys.argv[1:])
    dev, test = records(root, DEV), records(root, TEST, locked_rate())
    write(path, dict(dev=dev, test=test, **analyze(test)))
