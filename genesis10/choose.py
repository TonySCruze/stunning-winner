from .prepare import Path,sys,read,save,digest,meta
from .score import assess
from .world import practice,reward


def rank(r):
    return (r['placed']+r['done']-r['premature'],r['placed'],r['pairs'],-r['attempts'])


def choose(root):
    info=meta()
    assert info==read(root/'meta.json')
    fit=read(root/'fit.json')
    assert len(fit['history'])==3
    for i,e in enumerate(fit['history'],1):
        assert len(e['losses'])==8 and digest(root/f'epoch{i}.pt')==e['sha']
    assert len(read(root/'probabilities.json'))==25
    for c,r in zip(practice(),read(root/'practice.json'),strict=True):
        assert reward(c,r)==(r['event'],r['message'],r['reward'])
    results=assess(read(root/'dev.json'),'dev')
    best=max(range(1,4),key=lambda i:rank(results[f'epoch{i}']))
    hashes={f:digest(root/(f+'.json')) for f in ('lessons','dev','practice','probabilities')}
    return dict(**info,hashes=hashes,fit=fit,results=results,selected=best)


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
