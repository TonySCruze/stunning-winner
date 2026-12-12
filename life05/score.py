import sys
from pathlib import Path
from .choose import choose,evaluate,STYLES,SEEDS,read,save


def score(root):
    assert choose(root)==read(Path('research/LIFE-05-choices.json'))
    return {k:{split:{s:evaluate(root,k,split,s) for s in STYLES} for split in ('dev','test')} for k in SEEDS}


def summary(data,choices):
    s=choices['selected']
    checks=[]
    for row in data.values():
        b=row['test']['original']
        t=row['test'][s]
        checks.append(t['done']>=b['done']+2 and t['valid']>=b['valid'] and t['pairs']>=2)
    brief='LIFE-05 '+s+' prediction '+('met' if all(checks) else 'failed')
    return dict(passed=all(checks),brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
