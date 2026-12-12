import sys
from pathlib import Path
from .choose import choose,read,save,cases,metrics


def score(root):
    locks=choose(root)
    assert locks==read(Path('research/LIFE-11-choices.json'))
    data={}
    for k,lock in locks.items():
        data[k]={}
        for split in ('dev','test'):
            r=read(root/f'{split}-{k}.json')
            assert r['layer']==lock['layer'] and r['parent']==lock['parent']
            assert r['tasks']==list(cases(split))
            data[k][split]=dict(**r,scores=metrics(r['tasks'],r['turns']))
    return data


def summary(data,choices):
    def passed(s):
        return s['ask_customer/first']['hit']>=3 and s['ask_customer/first']['hit']>s['ask_customer/raw']['hit']
    ok=all(passed(h['test']['scores']) for h in data.values())
    brief='LIFE-11 first-person feedback prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
