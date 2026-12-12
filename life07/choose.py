from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from .prepare import paths
from .tasks import cases,metrics


def choose(root):
    parents=read(root/'parents.json')
    assert parents=={k:p.name for k,p in paths().items()}
    out={}
    for k,p in parents.items():
        f=root/f'dev-{k}.json'
        r=read(f)
        assert r['parent']==p
        out[k]=dict(parent=p,layer=r['layer'],digest=digest(f),scores=metrics(list(cases('dev')),r['turns']))
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
