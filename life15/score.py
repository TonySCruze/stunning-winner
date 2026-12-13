from life14.score import route
from .choose import history,choose,Path,sys,read,save
from .study import probes,sandbox,episode


def score(root):
    locks=choose(root)
    assert locks==read(Path('research/LIFE-15-choices.json'))
    out={}
    for k,lock in locks.items():
        h=history(root,k)
        tests={}
        for arm,sha in lock['endpoints'].items():
            data=read(root/k/f'test-{arm}.json')
            assert data['sha']==sha
            counts={}
            for (o,mem,cards),ep in zip(probes(),data['episodes'],strict=True):
                assert ep==episode(o,sandbox(),mem,cards,lambda _,i:ep['rows'][i]['turn'])
                counts[o['kind']]=counts.get(o['kind'],0)+int(route(ep))
            tests[arm]=dict(**data,counts=counts,total=sum(counts.values()),retained=sum(counts.values())-counts['plant'])
        out[k]=dict(**h,tests=tests)
    return out


def summary(data,choices):
    def passed(h):
        t=h['tests']
        a=t['replay']
        return (a['counts']['plant']>=3 and a['counts']['plant']>t['parent']['counts']['plant']
                and a['retained']>=6 and a['retained']>=t['foundation']['retained']-1
                and a['total']>t['recent']['total'])
    ok=all(passed(h) for h in data.values())
    brief='LIFE-15 rehearsal and greenhouse prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
