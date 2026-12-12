import sys
from pathlib import Path
from .choose import read,save,SEEDS,choose,history
from .study import probes,invoke


def score(root):
    assert choose(root)==read(Path('research/LIFE-08-choices.json'))
    data={}
    for k in SEEDS:
        h=history(root,k)
        rows=read(root/k/'test.json')
        assert [r['case'] for r in rows]==list(probes())
        counts={s:dict(agree=0,conflict=0) for s in ('raw','summary')}
        for r in rows:
            assert r['result']==invoke(r['turn']['text'],dict(ink=1,paper=1))
            c=r['case']
            o=c['order']
            r['hit']=r['result']==dict(status='shipped',item=o['item'],destination=o['room'])
            counts[c['mode']]['agree' if o['room']==c['old'] else 'conflict']+=r['hit']
        data[k]=dict(**h,test=rows,counts=counts)
    return data


def summary(data,choices):
    ok=all(c['summary']['conflict']>=c['raw']['conflict']+1 and c['summary']['agree']>=c['raw']['agree']
           for c in (d['counts'] for d in data.values()))
    brief='LIFE-08 summary prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
