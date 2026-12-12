from pathlib import Path
import sys
from autoresearch.runner import read,save
from lineage.store import Store
from life03.prepare import SEEDS,origin


def inputs(k):
    h=read(Path('research/LIFE-03.json'))[k]
    lock=read(Path('research/LIFE-03-choices.json'))[k]
    start,meta=origin(k)
    assert h['hashes']==lock['hashes'] and h['origin']==meta and start.name==h['hashes'][0]
    assert len(h['log'])==16 and len(h['hashes'])==17
    return h['log'],[start]+[Store(Path('runs/LIFE-03')/k).checkpoint(s) for s in h['hashes'][1:]]


if __name__=='__main__':
    for k in SEEDS:
        log,paths=inputs(k)
        save(Path(sys.argv[1])/f'{k}.json',dict(log=log,hashes=[p.name for p in paths]))
