import sys
from pathlib import Path
from combined.study import write
from .prepare import DEV, RATES
from .study import records

def choose(rows):
    totals = {str(r): 0 for r in RATES}
    for row, (s, r) in zip(rows, [(s, r) for s in DEV for r in RATES], strict=True):
        m, result = row['meta'], row['result']
        counts = result['strata']['acquisition']['adapted_counts']
        if (m['seed'], m['kind'], m['rate'], counts['n']) != (s, 'ID', r, 240):
            raise ValueError('Invalid development roster')
        if set(result['strata']) != {'acquisition'}:
            raise ValueError('Development contains transfer scores')
        totals[str(r)] += counts['changed']
    return dict(rate=max(RATES, key=lambda r: totals[str(r)]), correct=totals, cases=2400)

if __name__ == '__main__':
    write(Path(sys.argv[2]), choose(records(Path(sys.argv[1]), DEV)))
