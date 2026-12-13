from .prepare import *
from .study import rose
from life14.audit import check


def choose(root):
    h,f,a,b,fixed=inputs()
    assert read(root/'meta.json')==meta()
    ends={}
    hashes={}
    for arm in arms:
        path=root/arm/'fit.json'
        r=read(path)
        hashes[arm]=digest(path)
        ends[arm]=Store(root/arm).checkpoint(r['sha']).name
        for key in ('seed','awake','weight','epochs','tokens','simulated'):
            assert r[key]==f[key]
        if arm=='original':
            assert r['losses']==f['losses'] and r['trace']==f['trace']
        trace=sorted(r['trace'],key=lambda t:(t['epoch'],t['index']))
        assert [(t['epoch'],t['index']) for t in trace]==[(e,i) for e in range(3) for i in range(5)]
        for t in trace:
            i=t['index']
            assert t['coefficient']==0.25/len(a)
            if arm=='split':
                assert t['signs']==([True,False,True] if i in (1,2) else [fixed[i]])
            else:
                assert t['reward']==(1 if (b[i]['success'] if arm=='original' else fixed[i]) else -1)
        d=r['diagnostic']
        check(d['turn'])
        ep=d['job']
        assert ep==rose(h,lambda _,i:ep['rows'][i]['turn'])
        for row in ep['rows']:
            check(row['turn'])
        if arm=='original':
            assert [x['turn']['text'] for x in ep['rows']]==[x['turn']['text'] for x in h['log'][2]['jobs'][0]['rows']]
    return dict(endpoints=ends,hashes=hashes,meta=meta())


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
