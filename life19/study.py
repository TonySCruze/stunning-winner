from .prepare import *
from .world import day,practice,metrics,area
from life14.study import features,predict,monotonic,Random
from life16.explore import explore
from life16.study import key
from .world import credit
from .train import fit


def batch(k,log,sim):
    rng=Random(SEEDS[k]+log[-1]['day'])
    def actions(row):
        return [a for ep in row['jobs'] for a in ep['rows']]
    past=[]
    for row in log[:-1]:
        for ep in row['jobs']:
            for i,a in enumerate(ep['rows']):
                if row['day']<=68:
                    a={**a,**credit(ep['rows'][:i],a['turn']['text'],a['signs'],a['done'],a['evidence'])}
                past.append(a)
    recovery=[a for ep in rng.sample(list(recoveries(k)),2) for a in ep['rows']]
    demos=[a for ep in examples(k) for a in ep['rows']]
    awake=actions(log[-1])+rng.sample(past,4)+rng.sample(demos,4)+recovery
    return awake,[a for ep in sim['attempts'] for a in ep['rows']]


def train(m,k,folder,d,awake,dream):
    start=monotonic()
    bank=[]
    labels={}
    rows=awake+dream
    for j,x in enumerate(features(m,rows)):
        if not rows[j]['joint']:
            signs=rows[j]['signs']
            assert len(signs)==len(x[2]) or len(signs)==1
            labels[j]=signs
            x=(*x[:2],x[2][:len(signs)],*x[3:])
        bank.append(x)
    seconds=monotonic()-start
    return dict(**fit(m,bank,folder,k,d,'light',len(awake),labels,[a["factor"] for a in rows]),features=seconds)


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
    levels=levels_for(info)
    log=prior(k)
    previous=[]
    path=parent(k)
    for d in range(69,73):
        file=folder/f'day{d}.json'
        dream=folder/f'practice{d}.json'
        receipt=folder/f'fit{d}.json'
        m.validate(path)
        if not file.exists():
            live=torch.Generator().manual_seed(SEEDS[k]+10*d)
            save(file,day(k,state,cards,levels,lambda msg,i,failed:explore(m,msg,live) if failed else predict(m,msg)))
        row=read(file)
        if not dream.exists():
            gen=torch.Generator().manual_seed(SEEDS[k]+100*d)
            save(dream,practice(k,log+[row],previous,cards,lambda msg,i,failed:explore(m,msg,gen) if i or failed else predict(m,msg)))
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
    cards=campus(2671)
    for i,kind in enumerate(['plant','plant','stamp','team','direct','dated']):
        o,mem=fixture(cards,105,kind,i%4)
        yield dict(o,lead='Kindly'),mem,cards


def test(m,root,k):
    folder=root/k
    for arm,sha in read(Path('research/LIFE-19-choices.json'))[k]['endpoints'].items():
        file=folder/f'test-{arm}.json'
        if file.exists():
            continue
        m.validate(parent(k) if arm=='parent' else Store(folder).checkpoint(sha))
        from lineage.smollm import torch
        rows=[]
        for j,(o,mem,cards) in enumerate(probes()):
            gen=torch.Generator().manual_seed(SEEDS[k]+9000+j)
            def act(msg,i,failed):
                if i==0 and j<4:
                    return dict(text=wrong(o),supplied=True)
                return explore(m,msg,gen) if arm=='explore' and failed else predict(m,msg)
            rows.append(episode(k,o,sandbox(),mem,cards,0,act))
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
