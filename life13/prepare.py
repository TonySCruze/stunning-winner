import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from life11.prepare import paths as originals
from lineage.store import Store
from .world import lessons

def paths():
    locks=read(Path('research/LIFE-12-choices.json'))
    archive=read(Path('research/LIFE-12.json'))
    out={}
    for k,parent in originals().items():
        fit=archive[k]['fit']
        assert fit['parent']==locks[k]['parent']==parent.name
        assert fit['sha']==locks[k]['sha']
        out[k]=Store(Path('runs/LIFE-12')/k).checkpoint(fit['sha'])
    return out


if __name__=='__main__':
    root=Path(sys.argv[1])
    save(root/'parents.json',{k:p.name for k,p in paths().items()})
    save(root/'lessons.json',list(lessons()))
