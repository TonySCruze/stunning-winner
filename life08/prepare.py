import sys
from pathlib import Path
from autoresearch.runner import read,save
from lineage.store import digest
from life05.prepare import parent
from .world import SEEDS,stamp,fade


def origin(k):
    h=read(Path('research/LIFE-03.json'))[k]
    assert h['hashes'][-1]==parent(k).name
    memory=[]
    for row,fit in zip(h['log'][-4:],h['fits'][-4:]):
        o=row['order']
        assert digest(Path('runs/LIFE-03')/k/f"day{o['day']-12}.json")==fit['journal']
        memory=fade(memory,o['day'])
        memory.append(dict(day=o['day'],item=o['item'],done=row['attempts'][-1]['done'],
                           events=[a['event'] for a in row['attempts']]))
    return dict(parent=h['hashes'][-1],ancestry=h['origin']['ancestry'],seed=SEEDS[k],
                state=dict(day=28,date=stamp(28),stock=h['log'][-1]['attempts'][-1]['after'],memory=memory))


if __name__=='__main__':
    for k in SEEDS:
        save(Path(sys.argv[1])/f'{k}.json',origin(k))
