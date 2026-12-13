from .prepare import *
from .world import day,practice,metrics,area
from life14.study import features,predict,monotonic,Random
from life16.explore import explore
from life16.study import key
from life15.campus import experiences
from life17.train import fit


def batch(k,log,sim):
    rng=Random(SEEDS[k]+log[-1]['day'])
    def actions(row):
        return [a for ep in row['jobs'] for a in ep['rows']]
    past=[a for row in log[:-1] for a in (experiences(row) if row['day']<=64 else actions(row))]
    demos=[a for ep in examples(k) for a in ep['rows']]
    awake=actions(log[-1])+rng.sample(past,4)+rng.sample(demos,8)
    return awake,[a for ep in sim['attempts'] for a in ep['rows']]


def train(m,k,folder,d,awake,dream):
    start=monotonic()
    bank=[]
    labels={}
    rows=awake+dream
    for j,x in enumerate(features(m,rows)):
        if 'signs' in rows[j]:
            signs=rows[j]['signs']
            assert len(signs)==len(x[2]) or len(signs)==1
            labels[j]=signs
            x=(*x[:2],x[2][:len(signs)],*x[3:])
        bank.append(x)
    seconds=monotonic()-start
    return dict(**fit(m,bank,folder,k,d,'light',len(awake),labels),features=seconds)


def replay(k,state,cards,levels,row,log,previous,sim):
    turns=iter(a['turn'] for ep in row['jobs'] for a in ep['rows'])
    assert day(k,state,cards,levels,lambda *_:next(turns))==row
    turns=iter(a['turn'] for ep in sim['attempts'] for a in ep['rows'])
    assert practice(k,log+[row],previous,cards,lambda *_:next(turns))==sim


def develop(m,root,k):
    from lineage.smollm import torch
    folder=root/k
    folder.mkdir(exist_ok=True)
    info=origin(k)
    state,cards=info['state'],info['cards']
    levels=dict(Greenhouse=2,Depot=2)
    log=prior(k)
    previous=[]
    path=parent(k)
    for d in range(65,69):
        file=folder/f'day{d}.json'
        dream=folder/f'practice{d}.json'
        receipt=folder/f'fit{d}.json'
        m.validate(path)
        if not file.exists():
            save(file,day(k,state,cards,levels,lambda msg,i:predict(m,msg)))
        row=read(file)
        if not dream.exists():
            gen=torch.Generator().manual_seed(SEEDS[k]+100*d)
            save(dream,practice(k,log+[row],previous,cards,lambda msg,i:explore(m,msg,gen) if i else predict(m,msg)))
        sim=read(dream)
        replay(k,state,cards,levels,row,log,previous,sim)
        state,levels=row['closing'],row['levels']
        previous.append(key(sim['attempts'][0]))
        log.append(row)
        if not receipt.exists():
            r=train(m,k,folder,d,*batch(k,log,sim))
            save(receipt,dict(**r,parent=path.name,journal=digest(file),practice=digest(dream)))
        r=read(receipt)
        assert (r['parent'],r['journal'],r['practice'])==(path.name,digest(file),digest(dream))
        path=Store(folder).checkpoint(r['sha'])
        m.validate(path)
        save(folder/'active.json',dict(sha=path.name,state=state,cards=cards,levels=levels))
        print(k,d,levels,[metrics(ep) for ep in row['jobs']],flush=True)


def probes():
    cards=campus(2477)
    for i,kind in enumerate(['plant']*4+['direct','dated','stamp','team']):
        o,mem=fixture(cards,101,kind,i%4)
        yield dict(o,lead='Kindly'),mem,cards


def test(m,root,k):
    folder=root/k
    for arm,sha in read(Path('research/LIFE-18-choices.json'))[k]['endpoints'].items():
        file=folder/f'test-{arm}.json'
        if file.exists():
            continue
        m.validate(parent(k) if arm=='parent' else Store(folder).checkpoint(sha))
        rows=[episode(k,o,sandbox(),mem,cards,0,lambda msg,i:predict(m,msg)) for o,mem,cards in probes()]
        save(file,dict(sha=sha,episodes=rows))
        print(k,arm,flush=True)


if __name__=='__main__':
    root,split=Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        score(root)
    else:
        from lineage.smollm import SmolLM
        m=SmolLM()
        m.model.eval()
        for k in SEEDS:
            (develop if split=='dev' else test)(m,root,k)
