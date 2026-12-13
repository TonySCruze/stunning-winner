from .prepare import *
from random import Random
from math import isfinite


def measure(rows,split):
    counts={}
    for c,r in zip(cases(split),rows,strict=True):
        assert c==r['case']
        a,b=marks(r)
        d=counts.setdefault(c['skill'],Counter())
        d.update(semantic=int(a),format=int(b),joint=int(a and b))
        if c['side']==0:
            previous=a,b
        else:
            d.update(pairs=int(previous[0] and a),joint_pairs=int(all(previous) and a and b))
    total={key:sum(counts[k][key] for k in SKILLS) for key in ('semantic','format','joint','pairs','joint_pairs')}
    return dict(total=total,skills=counts)


def choose(root):
    assert read(root/'meta.json')==validate()
    dev=[]
    rng=Random(SEED)
    for e in (1,2):
        r=read(root/f'epoch{e}.json')
        order=list(range(160))
        rng.shuffle(order)
        assert r['order']==order and len(r['losses'])==20 and all(map(isfinite,r['losses']))
        assert r['sha']==digest(root/f'epoch{e}.pt')
        dev.append(measure(r['rows'],'dev')['total'])
    i=max(range(2),key=lambda j:tuple(dev[j][k] for k in ('pairs','joint_pairs','semantic')))
    r=read(root/f'epoch{i+1}.json')
    return dict(dev=dev,file=f'epoch{i+1}.pt',sha=r['sha'],layer=r['layer'],base=r['base'],frozen=r['frozen'],
                receipts=[digest(root/f'epoch{e}.json') for e in (1,2)],parent=digest(FOUNDER))


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
