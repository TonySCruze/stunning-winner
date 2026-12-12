import sys
from pathlib import Path
from autoresearch.runner import read,save
from .study import SEEDS,origin,orders,resolve,replay,Store,digest


def history(root,k):
    folder=root/k
    meta=origin(k)
    assert meta==read(root/f'{k}.json')
    state=meta['state']
    hashes=[meta['parent']]
    log=[]
    fits=[]
    for o in orders(k):
        o=resolve(o,state)
        n=o['day']
        file=folder/f'day{n}.json'
        row=read(file)
        state=replay(o,state,row)
        fit=read(folder/f'fit{n}.json')
        assert fit['parent']==hashes[-1] and fit['journal']==digest(file)
        assert len(fit['exposures'])==len(row['attempts'])
        Store(folder).checkpoint(fit['sha'])
        hashes.append(fit['sha'])
        log.append(row)
        fits.append(fit)
    assert read(folder/'active.json')==dict(sha=hashes[-1],state=state)
    bench=read(folder/'benchmark.json')
    assert bench['messages']==log[0]['attempts'][0]['messages']
    return dict(meta=meta,hashes=hashes,log=log,fits=fits,benchmark=bench)


def choose(root):
    out={}
    for k in SEEDS:
        h=history(root,k)
        out[k]=dict(hashes=h['hashes'],journals=[f['journal'] for f in h['fits']],
                    curve=[int(r['attempts'][-1]['done']) for r in h['log']])
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
