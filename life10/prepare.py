import sys
from pathlib import Path
from autoresearch.runner import read,save
from lineage.store import Store
from life08.world import stamp

SEEDS={'willow':1409,'alder':1423}


def parent(k):
    return Store(Path('runs/LIFE-09')/k).checkpoint(read(Path('research/LIFE-09-choices.json'))[k]['hashes'][-1])


def origin(k):
    state=read(Path('research/LIFE-09.json'))[k]['log'][-1]['closing']
    assert state['day']==44 and state['date']==stamp(44)
    assert state['memory'][-1]['events'][-1].endswith('to the east room.')
    active=read(Path('runs/LIFE-09')/k/'active.json')
    assert active==dict(sha=parent(k).name,state=state)
    return dict(parent=active['sha'],state=state,seed=SEEDS[k])


def orders(k):
    from random import Random
    rng=Random(SEEDS[k])
    for day,kind in enumerate(('direct','repeat','faded','missing','changed','repeat','expired','unknown'),45):
        past={'repeat':day-1,'changed':44,'faded':44,'expired':44}.get(kind)
        yield dict(day=day,kind=kind,past=past,knows=kind!='unknown',
                   item=rng.choice(['ink','paper']),room=rng.choice(['east','west']))


def resolve(o,state):
    if not o['past']:
        return o
    if o['past']==44:
        room='east'  # both verified final shipments
        if o['kind']=='changed':
            room='west'
    else:
        events=state['memory'][-1]['events']
        shipments=[s for s in events if 'I shipped ' in s]
        if not shipments:
            return dict(o,kind='missing',past=None)
        room=shipments[-1].split()[-2]
    return dict(o,room=room)


if __name__=='__main__':
    for k in SEEDS:
        save(Path(sys.argv[1])/f'{k}.json',origin(k))
