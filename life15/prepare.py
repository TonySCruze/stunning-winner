import sys
from pathlib import Path
from lineage.store import Store,digest
from autoresearch.runner import read,save
from .campus import lessons,SEEDS


def origin(k):
    root=Path('runs/LIFE-14')/k
    h=read(Path('research/LIFE-14.json'))[k]
    sha=read(Path('research/LIFE-14-choices.json'))[k]['hashes'][-1]
    active=read(root/'active.json')
    assert active==dict(sha=sha,state=h['log'][-1]['closing'],cards=h['meta']['cards'])
    assert active['state']['day']==56 and sha==h['fits'][-1]['sha']
    Store(root).checkpoint(sha)
    return dict(**active,seed=SEEDS[k])


def prior(k):
    return read(Path('research/LIFE-14.json'))[k]['log']


def parent(k):
    return Store(Path('runs/LIFE-14')/k).checkpoint(origin(k)['sha'])


if __name__=='__main__':
    root=Path(sys.argv[1])
    for k in SEEDS:
        save(root/f'{k}.json',origin(k))
    save(root/'lessons.json',list(lessons()))
