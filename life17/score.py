from .choose import *
from .study import probes,sandbox,episode
from life14.score import route
import json


def score(root):
    locks=choose(root)
    assert locks==read(Path('research/LIFE-17-choices.json'))
    out={}
    for arm,sha in locks['endpoints'].items():
        data=read(root/f'test-{arm}.json')
        assert data['sha']==sha
        counts={}
        for (o,mem,cards),ep in zip(probes(),data['episodes'],strict=True):
            assert ep==episode(o,sandbox(),mem,cards,lambda _,i:ep['rows'][i]['turn'])
            for row in ep['rows']:
                check(row['turn'])
            counts[o['kind']]=counts.get(o['kind'],0)+int(route(ep))
        out[arm]=dict(**data,counts=counts,retained=sum(counts.values())-counts['plant'],fit=read(root/arm/'fit.json'))
    return out


def summary(data,choices):
    c,s=data['corrected'],data['split']
    d=c['fit']['diagnostic']
    correction=json.loads(d['turn']['text'])==dict(name='find_example',arguments=dict(query='green tag'))
    split=(s['fit']['diagnostic']['conditional']['green']>d['conditional']['green']
           and s['counts']['plant']>c['counts']['plant'] and s['retained']>=c['retained'])
    brief=f'LIFE-17 correction {correction}, split {split}'
    return dict(passed=correction and split,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
