from .prepare import read,save,Path,sys,Store,digest,SEEDS,origin,parent,lessons
from .world import replay
from .lessons import nightly


def history(root,k):
    folder=root/k
    meta=origin(k)
    assert meta==read(root/f'{k}.json')
    assert read(root/'lessons.json')==list(lessons())
    state=meta['state']
    sha=parent(k).name
    fits=[]
    log=[]
    for d in range(52,57):
        file=root/'lessons.json' if d==52 else folder/f'day{d}.json'
        fit=read(folder/f'fit{d}.json')
        assert fit['parent']==sha and fit['journal']==digest(file)
        if d>52:
            row=read(file)
            state=replay(state,meta['cards'],row)
            log.append(row)
            n=len(list(nightly(row)))
        else:
            n=len(list(lessons()))
        assert fit['examples']==n and fit['epochs']==(10 if d==52 else 6)
        assert len(fit['losses'])==fit['epochs']*((n+11)//12)
        sha=Store(folder).checkpoint(fit['sha']).name
        fits.append(fit)
    assert read(folder/'active.json')==dict(sha=sha,state=state,cards=meta['cards'])
    return dict(meta=meta,log=log,fits=fits,benchmark=read(folder/'benchmark.json'))


def choose(root):
    out={}
    for k in SEEDS:
        h=history(root,k)
        out[k]=dict(hashes=[f['sha'] for f in h['fits']],journals=[f['journal'] for f in h['fits']],
                    filled=[ep['rows'][-1]['done'] for row in h['log'] for ep in row['jobs']])
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
