from .choose import *


def score(root):
    locks=choose(root)
    assert locks==read(Path('research/LIFE-18-choices.json'))
    out={}
    for k,lock in locks.items():
        h=history(root,k)
        tests={}
        for arm,sha in lock['endpoints'].items():
            data=read(root/k/f'test-{arm}.json')
            assert data['sha']==sha
            counts=dict(Greenhouse=0,Depot=0)
            for (o,mem,cards),ep in zip(probes(),data['episodes'],strict=True):
                assert ep==episode(k,o,sandbox(),mem,cards,0,lambda _,i:ep['rows'][i]['turn'])
                for a in ep['rows']:
                    check(a['turn'])
                    assert not a['hint']
                counts[area(o)]+=int(metrics(ep)['evidence'])
            tests[arm]=dict(**data,counts=counts,total=sum(counts.values()))
        out[k]=dict(**h,tests=tests)
    return out


def summary(data,choices):
    def passed(h):
        t=h['tests']
        return (any(row['jobs'][0]['level']==0 for row in h['log'])
                and any(metrics(ep)['recovery'] for row in h['log'] for ep in row['jobs'])
                and min(t['final']['counts'].values())>=3 and t['final']['total']>=t['parent']['total'])
    ok=all(passed(h) for h in data.values())
    brief='LIFE-18 prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
