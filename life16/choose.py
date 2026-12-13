from .prepare import sys,Path,read,save,Store,SEEDS,WEIGHTS,prior,origin,digest
from .study import key,training,replay
from math import isfinite


def history(root,k):
    folder=root/k
    info=origin(k)
    assert info==read(root/f'{k}.json')
    state,cards=info['state'],info['cards']
    log=prior(k)
    previous=[]
    simulations=[]
    fits=[]
    ends=dict(parent=info['sha'],**dict.fromkeys(WEIGHTS,info['sha']))
    for d in range(61,65):
        file=folder/f'day{d}.json'
        dream=folder/f'practice{d}.json'
        row,sim=read(file),read(dream)
        state=replay(state,cards,row,log,previous,sim)
        previous.append(key(sim['attempts'][0]))
        log.append(row)
        simulations.append(sim)
        awake,imagined=training(log,sim,k)
        for arm,w in WEIGHTS.items():
            r=read(folder/f'{arm}{d}.json')
            assert r['parent']==ends[arm] and r['journal']==digest(file) and r['practice']==digest(dream)
            assert r['weight']==w and r['awake']==len(awake) and r['seed']==SEEDS[k]+d
            assert r['simulated']==(len(imagined) if w else 0) and len(r['losses'])==3
            trace=sorted(r['trace'],key=lambda t:(t['epoch'],t['index']))
            assert [(t['epoch'],t['index']) for t in trace]==[(e,i) for e in range(3) for i in range(r['simulated'])]
            for t in trace:
                assert t['reward']==(1 if imagined[t['index']]['success'] else -1)
                assert t['coefficient']==w/len(awake) and isfinite(t['weighted_loss'])
            ends[arm]=Store(folder).checkpoint(r['sha']).name
            fits.append(dict(**r,day=d,arm=arm))
    assert read(folder/'active.json')==dict(sha=ends['light'],state=state,cards=cards)
    return dict(meta=info,log=log[-4:],practice=simulations,fits=fits,endpoints=ends)


def choose(root):
    out={}
    for k in SEEDS:
        h=history(root,k)
        out[k]=dict(endpoints=h['endpoints'],hashes=[f['sha'] for f in h['fits']],
                    journals=[[f['journal'],f['practice']] for f in h['fits']],
                    filled=[ep['rows'][-1]['done'] for r in h['log'] for ep in r['jobs']])
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
