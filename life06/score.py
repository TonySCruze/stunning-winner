import sys
from pathlib import Path
from .choose import read,save,choose,measure,cases


def score(root):
    lock=choose(root)
    assert lock==read(Path('research/LIFE-06-choices.json'))
    return {split:dict(tasks=list(cases(split)),models={k:measure(root,k,split,r['parent'])
            for k,r in lock.items()}) for split in ('dev','test')}


def summary(data,choices):
    ok=True
    for k in ('willow-day28','alder-day28'):
        s=data['test']['models'][k]['scores']
        ok &= all(s[f]['done']>=6 and s[f]['pairs']>=2 for f in ('lookup','direct'))
        ok &= s['combined']['done']<=4
    brief='LIFE-06 combined-task bottleneck prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
