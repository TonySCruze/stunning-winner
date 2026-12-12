import sys
from pathlib import Path
from autoresearch.runner import read,save
from .choose import checked,choose,curve,SEEDS


def score(root):
    assert choose(root)==read(Path('research/LIFE-04-choices.json'))
    return {k:{s:checked(root,k,s) for s in ('dev','test')} for k in SEEDS}


def summary(data,choices):
    passed=True
    for k in SEEDS:
        for split in ('dev','test'):
            c=curve(data[k][split])
            passed &= c[-1]['correct']-c[0]['correct']>=.05
    brief='LIFE-04 destination learning prediction '+('met' if passed else 'failed')
    return dict(passed=passed,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
