import sys
from pathlib import Path
from autoresearch.runner import read,save
from lineage.store import Store


def paths():
    out={}
    archive=read(Path('research/LIFE-10.json'))
    locks=read(Path('research/LIFE-10-choices.json'))
    for k in ('willow','alder'):
        root=Path('runs/LIFE-10')/k
        state=archive[k]['log'][-1]['closing']
        sha=locks[k]['hashes'][-1]
        assert state['day']==52 and read(root/'active.json')==dict(state=state,sha=sha)
        out[k]=Store(root).checkpoint(sha)
    return out


if __name__=='__main__':
    save(Path(sys.argv[1])/'parents.json',{k:p.name for k,p in paths().items()})
