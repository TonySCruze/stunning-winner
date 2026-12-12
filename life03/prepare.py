from pathlib import Path
import sys
from autoresearch.runner import read,save
from lineage.store import Store,digest
from life02.prepare import source
from life02.world import closing, replay, schedule

SEEDS={'willow':751,'alder':863}


def origin(k):
    root=Path('runs/LIFE-02')/k
    branch=Store(root/'D')
    lock=read(Path('research/LIFE-02-choices.json'))[k]
    assert digest(branch.manifest)==lock['manifest'] and digest(root/'practice.json')==lock['practice']
    prior,identity=source(k)
    assert prior.name==branch.read()['parent']==lock['parent']
    practice=replay(schedule(k,'practice'),identity['stock'],'A',read(root/'practice.json'))
    path=branch.checkpoint(lock['sha'])
    return path,dict(parent=path.name,seed=SEEDS[k],ancestry=identity['ancestry'],
                     manifest=lock['manifest'],practice=lock['practice'],stock=closing(practice),previous=practice[-1])


if __name__=='__main__':
    for k in SEEDS:
        save(Path(sys.argv[1])/f'{k}.json',origin(k)[1])
