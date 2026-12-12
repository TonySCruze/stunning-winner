from pathlib import Path
import sys
from autoresearch.runner import read,save
from lineage.store import Store,digest
from life02.world import metrics,apply
from .prepare import SEEDS,origin
from .world import orders,replay


def history(root,k):
    meta=origin(k)[1]
    assert meta==read(root/f'{k}.json')
    folder=root/k
    prev,stock=meta['previous'],meta['stock']
    hashes=[meta['parent']]
    log=[]
    fits=[]
    shadows=[]
    hits=[]
    for n,o in enumerate(orders(k),1):
        file=folder/f'day{n}.json'
        row=read(file)
        fit=read(folder/f'fit{n}.json')
        shadow=read(folder/f'shadow{n}.json')
        assert fit['parent']==hashes[-1] and fit['journal']==digest(file)
        Store(folder).checkpoint(fit['sha'])
        hashes.append(fit['sha'])
        before=stock.copy()
        before[o['item']]=before.get(o['item'],0)+2
        hits.append([apply(o,s.copy(),t,'A')[0] for s,t in zip([before,row['attempts'][0]['after']],shadow)])
        stock=replay(o,stock,prev,row)
        assert len(shadow)==len(row['attempts'])==len(fit['exposures'])
        for a,e in zip(row['attempts'],fit['exposures']):
            assert a['done']==e['success'] and e['tokens']==a['turn']['input_tokens']+len(a['turn']['ids'])
        log.append(row)
        fits.append(fit)
        shadows.append(shadow)
        prev=row
    return dict(origin=meta,log=log,fits=fits,shadows=shadows,hashes=hashes,hits=hits)


def choose(root):
    out={}
    for k in SEEDS:
        h=history(root,k)
        out[k]=dict(hashes=h['hashes'],early=metrics(h['log'][:8]),late=metrics(h['log'][8:]),
                    frozen_first=sum(a[0] for a in h['hits'][8:]),frozen_retry=sum(sum(a[1:]) for a in h['hits']))
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
