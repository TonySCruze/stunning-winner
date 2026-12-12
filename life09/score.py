import sys
from pathlib import Path
from .choose import read,save,SEEDS,choose,history
from .study import probes,invoke


def score(root):
    assert choose(root)==read(Path('research/LIFE-09-choices.json'))
    data={}
    for k in SEEDS:
        h=history(root,k)
        rows=read(root/k/'test.json')
        assert [r['case'] for r in rows]==list(probes())
        counts={t:{mode:[0]*4 for mode in ('full','fading','absent')} for t in ('repeat','changed')}
        cache={}
        for r in rows:
            c=r['case']
            assert cache.setdefault(str(c['messages']),r['turn'])==r['turn']
            assert r['result']==invoke(r['turn']['text'],dict(ink=1,paper=1))
            o=c['order']
            r['hit']=r['result']==dict(status='shipped',item=o['item'],destination=o['room'])
            counts[c['task']][c['mode']][c['age']-1]+=r['hit']
        data[k]=dict(**h,test=rows,counts=counts,unique=len(cache))
    return data


def summary(data,choices):
    def passed(c):
        a,b=c['repeat'],c['changed']
        n=sum(a['full'][1:])
        return n>=9 and n>sum(a['fading'][1:]) and sum(b['fading'][1:])>sum(b['full'][1:])
    ok=all(passed(d['counts']) for d in data.values())
    brief='LIFE-09 memory prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
