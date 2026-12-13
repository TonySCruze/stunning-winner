from .choose import history,choose,Path,sys,read,save
from .study import probes,sandbox,episode
from .world import campus,PLAN,json


def route(ep):
    o=ep['order']
    acts=[json.loads(a['turn']['text']) for a in ep['rows']]
    if not ep['rows'][-1]['done'] or [a['name'] for a in acts]!=PLAN[o['kind']]:
        return False
    if o['kind'] in ('plant','team','stamp'):
        for i,a in enumerate(ep['rows'][:-1]):
            k=o['tag'] if i else o['key']
            topic='tag' if i else o['kind']
            if not any(c['current'] and c['key']==k and c['topic']==topic for c in a['result']['records']):
                return False
    return True


def score(root):
    locks=choose(root)
    assert locks==read(Path('research/LIFE-14-choices.json'))
    out={}
    for k,lock in locks.items():
        h=history(root,k)
        tests=[]
        pairs={}
        transfer={}
        for d,sha in enumerate(lock['hashes'],52):
            data=read(root/k/f'test{d}.json')
            assert data['sha']==sha
            tests.append(data)
            cards=h['meta']['cards']
            for (o,mem,mode),ep in zip(probes(cards,d),data['episodes'],strict=True):
                source=campus(1821) if mode=='transfer' else cards
                assert ep==episode(o,sandbox(),mem,source,lambda _,i:ep['rows'][i]['turn'],mode)
                if mode=='transfer':
                    transfer.setdefault(str(d),[]).append(route(ep))
                else:
                    pairs.setdefault((o['day'],o['key']),[]).append(ep['rows'][0])
        assert len(pairs)==8
        before=after=linked=0
        info=[]
        for row in h['log']:
            for job in row['jobs']:
                o=job['order']
                a,b=pairs[o['day']+1,o['key']]
                assert a['messages']==b['messages']
                before+=a['done']
                after+=b['done']
                linked+=route(job) and b['done']
                info.append(dict(day=o['day'],key=o['key'],discovered=route(job),before=a['done'],after=b['done']))
        out[k]=dict(**h,tests=tests,transfer=transfer,pairs=info,before=before,after=after,linked=linked)
    return out


def summary(data,choices):
    ok=all(h['after']>=6 and h['after']>h['before'] and h['linked']>=5 and
           sum(h['transfer']['56'][:4])>=3 for h in data.values())
    brief='LIFE-14 overnight reuse prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
