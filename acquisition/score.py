import sys
from pathlib import Path
from statistics import mean, stdev
from combined.study import write
from .prepare import DEV, TEST
from .study import records
from .evaluate import STRATA

def interval(ds):
    center = mean(ds)
    margin = 2.2621571628540993 * stdev(ds) / len(ds)**.5
    return [center, center-margin, center+margin]

def analyze(rows):
    if len(rows) != 10:
        raise ValueError('Expected ten test worlds')
    groups, gains = {}, {}
    for name in STRATA:
        a = [row['result']['strata'][name]['adapted_counts'] for row in rows]
        f = [row['result']['strata'][name]['freeze_counts'] for row in rows]
        if any(x['conflicts'] == 0 for x in a):
            raise ValueError(f'Inconclusive: zero conflicts in {name}')
        gains[name] = [(x['learned'] - y['learned']) / x['conflicts'] for x, y in zip(a, f, strict=True)]
        groups[name] = dict(conflict_changed=mean(x['learned']/x['conflicts'] for x in a),
                            frozen_conflict_changed=mean(x['learned']/x['conflicts'] for x in f),
                            changed=mean(x['changed']/x['n'] for x in a),
                            frozen_changed=mean(x['changed']/x['n'] for x in f),
                            retained=mean(x['retained']/x['n'] for x in a),
                            gain=interval(gains[name]))
    contrasts = {f'{a}_minus_{b}': interval([x-y for x, y in zip(gains[a], gains[b], strict=True)])
                 for a, b in (('acquisition', 'novel'), ('acquisition', 'familiar'), ('familiar', 'novel'))}
    passed = (groups['acquisition']['conflict_changed'] >= .5 and groups['acquisition']['gain'][1] > 0
              and contrasts['acquisition_minus_novel'][1] > 0)
    return dict(passed=passed, strata=groups, contrasts=contrasts)

if __name__ == '__main__':
    root = Path(sys.argv[1])
    dev, test = records(root, DEV), records(root, TEST)
    write(Path(sys.argv[2]), dict(dev=dev, test=test, **analyze(test)))
