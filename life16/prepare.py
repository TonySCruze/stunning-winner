import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from lineage.store import Store

SEEDS={'willow':2111,'alder':2131}
WEIGHTS={'light':0.25,'none':0.0,'full':1.0}


def prior(k):
    return read(Path('research/LIFE-15.json'))[k]['log']


def origin(k):
    h=read(Path('research/LIFE-15.json'))[k]
    sha=read(Path('research/LIFE-15-choices.json'))[k]['endpoints']['replay']
    assert sha==h['endpoints']['replay']
    active=read(Path('runs/LIFE-15')/k/'active.json')
    assert active==dict(sha=sha,state=h['log'][-1]['closing'],cards=h['meta']['cards'])
    assert active['state']['day']==60
    return dict(**active,seed=SEEDS[k])


def parent(k):
    return Store(Path('runs/LIFE-15')/k).checkpoint(origin(k)['sha'])


if __name__=='__main__':
    root=Path(sys.argv[1])
    for k in SEEDS:
        save(root/f'{k}.json',origin(k))
