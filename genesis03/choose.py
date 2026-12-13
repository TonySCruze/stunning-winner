from .prepare import *
from random import Random
from math import isfinite


def choose(root):
    info=meta()
    assert info==read(root/'meta.json')
    arms=dict(parent=info['parent'],archive=info['archived'])
    receipts={}
    for arm in ARMS:
        rng=Random(SEED)
        f=root/f'{arm}.json'
        receipts[arm]=digest(f)
        rows=read(f)['history']
        assert len(rows)==7
        for e,r in enumerate(rows[1:],1):
            order=list(range(160))
            rng.shuffle(order)
            assert order==r['order'] and len(r['losses'])==20 and all(map(isfinite,r['losses']))
            if e in (2,6):
                assert r['sha']==digest(root/f'{arm}{e}.pt')
                arms[arm+str(e)]=r['sha']
        if arm=='single':
            assert abs(rows[1]['losses'][0]-read(ROOT/'epoch1.json')['losses'][0])<0.0001
    return dict(arms=arms,receipts=receipts)


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
