import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from lineage.store import Store
from life13.prepare import paths
from .world import SEEDS,campus
from .lessons import lessons


def origin(k):
    h=read(Path('research/LIFE-13.json'))[k]['fit']
    assert h['parent']==paths()[k].name
    assert h['sha']==read(Path('research/LIFE-13-choices.json'))[k]['sha']
    state=read(Path('runs/LIFE-10')/k/'active.json')['state']
    assert state['day']==52
    return dict(parent=h['sha'],seed=SEEDS[k],state=dict(**state,lights={}),cards=campus(SEEDS[k]))


def parent(k):
    return Store(Path('runs/LIFE-13')/k).checkpoint(origin(k)['parent'])


if __name__=='__main__':
    root=Path(sys.argv[1])
    for k in SEEDS:
        save(root/f'{k}.json',origin(k))
    save(root/'lessons.json',list(lessons()))
