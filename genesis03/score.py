from .choose import *


def measure(rows):
    assert [r['case'] for r in rows]==list(probes())
    result={}
    for label,novel in [('same',False),('new',True)]:
        sub=[r for r in rows if r['case']['novel']==novel]
        paired=list(zip(sub[::2],sub[1::2],strict=True))
        result[label]=dict(semantic=sum(marks(r)[0] for r in sub),format=sum(marks(r)[1] for r in sub),
            pairs=sum(marks(a)[0] and marks(b)[0] for a,b in paired),
            exact_pairs=sum(a['output'].strip().lower().rstrip('.!')==a['case']['answer'] and b['output'].strip().lower().rstrip('.!')==b['case']['answer'] for a,b in paired),
            constant=sum(a['output'].strip().lower().rstrip('.!')==b['output'].strip().lower().rstrip('.!') for a,b in paired))
    return result


def score(root):
    lock=choose(root)
    assert lock==read(Path('research/GENESIS-03-choices.json'))
    out={}
    for arm,sha in lock['arms'].items():
        r=read(root/f'test-{arm}.json')
        assert r['sha']==sha
        out[arm]=dict(**r,metrics=measure(r['rows']))
    return dict(fits={a:read(root/f'{a}.json') for a in ARMS},tests=out)


def summary(data,choices):
    p={a:r['metrics']['new']['pairs'] for a,r in data['tests'].items()}
    effects=dict(wording=[p[b+e]-p[a+e] for a,b in [('single','varied'),('deep','both')] for e in ('2','6')],
                 depth=[p[b+e]-p[a+e] for a,b in [('single','deep'),('varied','both')] for e in ('2','6')],
                 repetition=[p[a+'6']-p[a+'2'] for a in ARMS])
    ok=sum(effects['wording'])>=8 and sum(x>0 for x in effects['wording'])>=3
    brief='GENESIS-03 wording prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief,effects=effects),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
