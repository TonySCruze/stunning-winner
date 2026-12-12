import sys
from pathlib import Path
from .choose import read,save,SEEDS,choose,history,replay
from .cases import probes


def score(root):
    assert choose(root)==read(Path('research/LIFE-10-choices.json'))
    data={}
    for k in ['base',*SEEDS]:
        h=history(root,k) if k!='base' else dict(log=[],fits=[])
        rows=read(root/k/'test.json')
        counts={}
        cache={}
        for c,r in zip(probes(),rows,strict=True):
            replay(c['order'],c['state'],r)
            acts=r['attempts']
            for a in acts:
                assert cache.setdefault(str(a['messages']),a['turn'])==a['turn']
            kind=r['order']['kind']
            seq=[a['result']['status'] for a in acts]
            done=acts[-1]['done']
            target={'repeat':['memory','shipped'],'faded':['memory','customer','shipped'],
                    'missing':['customer','shipped'],'unknown':['customer']}.get(kind,['shipped'])
            ok=(seq==target and done) if kind!='unknown' else seq[0]=='customer' and 'shipped' not in seq
            v=counts.setdefault(kind,dict(target=0,filled=0))
            v['target']+=int(ok)
            v['filled']+=int(done)
        data[k]=dict(**h,test=rows,counts=counts,unique=len(cache))
    return data


def summary(data,choices):
    ok=all(all(v['target']==2 for v in data[k]['counts'].values()) for k in SEEDS)
    brief='LIFE-10 selective information seeking '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
