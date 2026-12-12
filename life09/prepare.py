import sys
from pathlib import Path
from autoresearch.runner import read,save
from lineage.store import Store
from life08.world import orders as original,stamp

SEEDS={'willow':1301,'alder':1327}


def parent(k):
    return Store(Path('runs/LIFE-08')/k).checkpoint(read(Path('research/LIFE-08-choices.json'))[k]['hashes'][-1])


def origin(k):
    state=read(Path('research/LIFE-08.json'))[k]['log'][-1]['closing']
    assert state['day']==36 and state['date']==stamp(36)
    active=read(Path('runs/LIFE-08')/k/'active.json')
    assert active==dict(sha=parent(k).name,state=state)
    return dict(parent=active['sha'],state=state,seed=SEEDS[k])


def orders(k):
    from random import Random
    rows=original(k)
    Random(SEEDS[k]).shuffle(rows)
    return [dict(o,day=n) for n,o in enumerate(rows,37)]


if __name__=='__main__':
    for k in SEEDS:
        save(Path(sys.argv[1])/f'{k}.json',origin(k))
