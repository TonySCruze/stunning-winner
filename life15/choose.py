from .prepare import SEEDS,sys,Path,Store,read,save,prior,origin,digest,lessons
from .campus import replay,batches,experiences


def history(root,k):
    folder=root/k
    meta=origin(k)
    assert meta==read(root/f'{k}.json')
    assert list(lessons())==read(root/'lessons.json')
    log=prior(k)
    state=meta['state']
    ends=dict(parent=meta['sha'],foundation=meta['sha'])
    fits=[]
    for day in range(56,61):
        file=root/'lessons.json' if day==56 else folder/f'day{day}.json'
        if day>56:
            row=read(file)
            state=replay(state,meta['cards'],row)
            log.append(row)
            sets=batches(log,k)
        else:
            sets={'foundation':read(file)}
        for arm,rows in sets.items():
            r=read(folder/f'{arm}{day}.json')
            assert r['journal']==digest(file) and r['parent']==ends[arm]
            assert r['examples']==len(rows) and r['seed']==SEEDS[k]+day
            assert len(r['losses'])==(100 if day==56 else 3)
            ends[arm]=Store(folder).checkpoint(r['sha']).name
            fits.append(dict(**r,arm=arm,day=day))
        if day==56:
            ends['recent']=ends['replay']=ends['foundation']
    assert read(folder/'active.json')==dict(sha=ends['replay'],state=state,cards=meta['cards'])
    return dict(meta=meta,log=log[-4:],fits=fits,endpoints=ends,
                credit=[[dict(success=a['success'],reason=a['reason']) for a in experiences(r)] for r in log[-4:]])


def choose(root):
    out={}
    for k in SEEDS:
        h=history(root,k)
        out[k]=dict(endpoints=h['endpoints'],hashes=[f['sha'] for f in h['fits']],
                    journals=[f['journal'] for f in h['fits']],
                    filled=[ep['rows'][-1]['done'] for row in h['log'] for ep in row['jobs']])
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
