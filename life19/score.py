from .choose import *


def score(root):
    locks=choose(root)
    assert locks==read(Path('research/LIFE-19-choices.json'))
    out={}
    for k,lock in locks.items():
        h=history(root,k)
        tests={}
        for arm,sha in lock['endpoints'].items():
            data=read(root/k/f'test-{arm}.json')
            assert data['sha']==sha
            for j,((o,mem,cards),ep) in enumerate(zip(probes(),data['episodes'],strict=True)):
                assert ep==episode(k,o,sandbox(),mem,cards,0,lambda _,i,f:ep['rows'][i]['turn'])
                for i,a in enumerate(ep['rows']):
                    assert not a['hint']
                    if j<4 and i==0:
                        assert a['turn']==dict(text=wrong(o),supplied=True) and not a['done']
                    else:
                        check(a['turn'])
                        sampled=arm=='explore' and i>0 and not ep['rows'][i-1]['success']
                        assert all(('sample_probability' in mask)==sampled for mask in a['turn']['masks'])
            m=list(map(metrics,data['episodes']))
            tests[arm]=dict(**data,recovered=sum(x['done'] for x in m[:4]),
                            evidenced=sum(x['evidence'] for x in m[:4]),retained=sum(x['evidence'] for x in m[4:]))
        out[k]=dict(**h,tests=tests)
    return out


def summary(data,choices):
    def passed(h):
        t=h['tests']
        return (any(metrics(ep)['recovery'] for row in h['log'] for ep in row['jobs'])
                and t['final']['recovered']>t['parent']['recovered']
                and t['final']['retained']>=t['parent']['retained'])
    ok=all(passed(h) for h in data.values())
    brief='LIFE-19 prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
