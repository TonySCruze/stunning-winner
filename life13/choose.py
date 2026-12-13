from .prepare import sys,Path,read,save,paths,digest,lessons
from .world import metrics
from lineage.store import Store


def results(root,k,split,fit):
    out={}
    for arm in ('parent','trained'):
        p=root/k/f'{split}-{arm}.json'
        data=read(p)
        assert data['sha']==fit['parent' if arm=='parent' else 'sha']
        out[arm]=dict(scores=metrics(data['episodes'],split),digest=digest(p))
    return out


def choose(root):
    assert read(root/'lessons.json')==list(lessons())
    parents=read(root/'parents.json')
    assert parents=={k:p.name for k,p in paths().items()}
    out={}
    for k,p in parents.items():
        fit=read(root/k/'fit.json')
        assert fit['parent']==p and fit['lessons']==digest(root/'lessons.json')
        assert len(fit['losses'])==104 and Store(root/k).checkpoint(fit['sha']).name!=p
        out[k]=dict(parent=p,sha=fit['sha'],fit=digest(root/k/'fit.json'),dev=results(root,k,'dev',fit))
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
