from pathlib import Path
import sys
from autoresearch.runner import read,save
from life.choose import skills
from life02.world import metrics
from .world import orders,replay,SNAPS
from .choose import history,choose,SEEDS


def score(root):
    assert choose(root)==read(Path('research/LIFE-03-choices.json'))
    data={}
    for k in SEEDS:
        h=history(root,k)
        h['tests']=[]
        for n in SNAPS:
            test=read(root/k/f'test{n}.json')
            assert test['sha']==h['hashes'][n] and len(test['log'])==4
            stock=h['origin']['stock']
            for o,row in zip(orders(k,True),test['log']):
                stock=replay(o,stock,None,row)
            test.update(metrics=metrics(test['log']),skills=skills(test['probes']))
            h['tests'].append(test)
        data[k]=h
    return data


def summary(data,choices):
    ok=all(v['late']['first']>=max(v['early']['first'],v['frozen_first'])+2 and v['late']['done']>=v['early']['done'] for v in choices.values())
    brief='LIFE-03 daily learning prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief+'\n'+'\n'.join(f"- {k} first deliveries {v['early']['first']} then {v['late']['first']} per eight days" for k,v in choices.items())


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
