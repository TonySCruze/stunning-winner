from life16.prepare import sys,Path,read,save,Store,SEEDS,digest
from life14.world import campus
from life14.lessons import practice as fixture,sandbox,intended
from .world import episode,order,json


def origin(k):
    active=read(Path('runs/LIFE-18')/k/'active.json')
    h=read(Path('research/LIFE-18.json'))[k]
    assert active==dict(sha=h['endpoints']['final'],state=h['log'][-1]['closing'],cards=h['meta']['cards'],levels=h['log'][-1]['levels'])
    return active


def parent(k):
    return Store(Path('runs/LIFE-18')/k).checkpoint(origin(k)['sha'])


def prior(k):
    return read(Path('research/LIFE-18.json'))[k]['log']


def levels_for(info):
    old=info['levels']
    return dict(plant=old['Greenhouse'],team=old['Depot'],stamp=old['Depot'])


def wrong(o):
    alt={'low':'high','high':'low','east':'west','west':'east'}
    return intended(dict(o,target=alt[o['target']]),2 if o['kind']=='plant' else 1)


def recoveries(k):
    for j,kind in enumerate(('plant','stamp','plant','team')):
        cards=campus(2610+j)
        o=order(cards,40+j,kind,j)
        calls=[wrong(o)]+[intended(o,i) for i in range(3 if kind=='plant' else 2)]
        yield episode(k,o,sandbox(),[],cards,j%3,lambda _,i,failed:dict(text=calls[i]))


def examples(k):
    for j,level in enumerate((2,1,0)):
        cards=campus(2511+j)
        for kind in ('plant','stamp','team','direct','dated'):
            o,mem=fixture(cards,30+j,kind,j)
            yield episode(k,o,sandbox(),mem,cards,level,lambda _,i,failed:dict(text=intended(o,i)))


def review():
    for j,ep in enumerate(recoveries('alder')):
        for i,a in enumerate(ep['rows'][1:]):
            yield f'recovery-{j}-{i}',a
    for ep in examples('willow'):
        for i,a in enumerate(ep['rows']):
            yield f"{ep['level']}-{ep['order']['kind']}-{i}",a
    cards=campus(2511)
    o=order(cards,30,'plant',0)
    wrong='blue' if o['tag']!='blue' else 'red'
    actions=[intended(o,0),json.dumps(dict(name='find_example',arguments=dict(query=wrong+' tag')),separators=(',',':')),intended(o,1),intended(o,2)]
    ep=episode('alder',o,sandbox(),[],cards,2,lambda _,i,failed:dict(text=actions[i]),True)
    yield 'simulation-mismatch',ep['rows'][2]
    ep=episode('alder',o,sandbox(),[],cards,1,lambda _,i,failed:dict(text=intended(o,i+1)),True,o['tag'])
    yield 'simulation-retry',ep['rows'][0]


def validate():
    families=read(Path('research/LIFE-19-prompts.json'))['families']
    for key,a in review():
        f=families[key]
        assert [x['content'] for x in a['messages']]==[f['system'],f['user']]
        assert f['reference_response']==a['turn']['text']


if __name__=='__main__':
    validate()
    root=Path(sys.argv[1])
    for k in SEEDS:
        parent(k)
        save(root/f'{k}.json',origin(k))

