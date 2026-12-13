from .study import *
from life14.audit import check


def history(root,k):
    folder=root/k
    info=origin(k)
    assert info==read(root/f'{k}.json')
    state,cards=info['state'],info['cards']
    levels=levels_for(info)
    log=prior(k)
    previous=[]
    sims=[]
    fits=[]
    sha=parent(k).name
    for d in range(69,73):
        file=folder/f'day{d}.json'
        dream=folder/f'practice{d}.json'
        row,sim=read(file),read(dream)
        replay(k,state,cards,levels,row,log,previous,sim)
        state,levels=row['closing'],row['levels']
        previous.append(key(sim['attempts'][0]))
        log.append(row)
        sims.append(sim)
        for ep in row['jobs']+sim['attempts']:
            for a in ep['rows']:
                check(a['turn'])
        awake,imagined=batch(k,log,sim)
        r=read(folder/f'fit{d}.json')
        assert (r['parent'],r['journal'],r['practice'])==(sha,digest(file),digest(dream))
        assert (r['seed'],r['awake'],r['simulated'],r['weight'])==(SEEDS[k]+d,len(awake),len(imagined),0.25)
        trace=sorted(r['trace'],key=lambda t:(t['epoch'],t['index']))
        assert [(t['epoch'],t['index'],t['signs'],t['coefficient']) for t in trace]==[
            (e,i,a['signs'],0.25*a['factor']/len(awake)) for e in range(3) for i,a in enumerate(imagined)]
        sha=Store(folder).checkpoint(r['sha']).name
        fits.append(r)
    assert read(folder/'active.json')==dict(sha=sha,state=state,cards=cards,levels=levels)
    return dict(meta=info,log=log[-4:],practice=sims,fits=fits,endpoints=dict(parent=info['sha'],final=sha,explore=sha))


def choose(root):
    validate()
    out={}
    for k in SEEDS:
        h=history(root,k)
        out[k]=dict(endpoints=h['endpoints'],journals=[[f['journal'],f['practice'],f['sha']] for f in h['fits']],
                    levels=h['log'][-1]['levels'],waking=[metrics(e) for row in h['log'] for e in row['jobs']])
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
