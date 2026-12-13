from time import monotonic
from life14.study import features,predict
from life14.world import campus
from life14.lessons import practice,sandbox
from .prepare import sys,Path,read,save,Store,SEEDS,WEIGHTS,parent,prior,origin,digest
from .practice import live_day,run_practice,training,replay,select,episode
from .explore import explore
from .train import fit


def key(ep):
    return ep['order']['kind'],ep['order']['key']


def develop(m,root,k):
    from lineage.smollm import torch
    folder=root/k
    folder.mkdir(exist_ok=True)
    info=origin(k)
    assert read(root/f'{k}.json')==info
    state,cards=info['state'],info['cards']
    log=prior(k)
    previous=[]
    paths=dict.fromkeys(WEIGHTS,parent(k))
    for d in range(61,65):
        file=folder/f'day{d}.json'
        dream=folder/f'practice{d}.json'
        m.validate(paths['light'])
        if not file.exists():
            save(file,live_day(state,cards,lambda msg,i:predict(m,msg)))
        row=read(file)
        if not dream.exists():
            gen=torch.Generator().manual_seed(SEEDS[k]+100*d)
            def act(msg,attempt,i):
                t=explore(m,msg,gen) if attempt else predict(m,msg)
                assert t['seconds']<90
                return t
            save(dream,run_practice(log+[row],previous,cards,act))
        sim=read(dream)
        state=replay(state,cards,row,log,previous,sim)
        previous.append(key(sim['attempts'][0]))
        log.append(row)
        awake,imagined=training(log,sim,k)
        bank=None
        for arm in WEIGHTS:
            receipt=folder/f'{arm}{d}.json'
            if not receipt.exists():
                m.validate(paths[arm])
                start=monotonic()
                if bank is None:
                    bank=list(features(m,awake+imagined))
                seconds=monotonic()-start
                r=fit(m,bank,folder,k,d,arm,len(awake))
                save(receipt,dict(**r,features=seconds,parent=paths[arm].name,journal=digest(file),practice=digest(dream)))
            r=read(receipt)
            assert r['parent']==paths[arm].name and r['journal']==digest(file) and r['practice']==digest(dream)
            paths[arm]=Store(folder).checkpoint(r['sha'])
        save(folder/'active.json',dict(sha=paths['light'].name,state=state,cards=cards))
        print(k,d,flush=True)


def probes():
    cards=campus(2237)
    for kind in ('direct','dated','team','stamp','plant'):
        for i in range(4) if kind=='plant' else (0,3):
            o,mem=practice(cards,94,kind,i)
            yield dict(o,lead='Kindly'),mem,cards


def test(m,root,k):
    folder=root/k
    locks=read(Path('research/LIFE-16-choices.json'))[k]
    for arm,sha in locks['endpoints'].items():
        file=folder/f'test-{arm}.json'
        if file.exists():
            continue
        m.validate(parent(k) if arm=='parent' else Store(folder).checkpoint(sha))
        rows=[episode(o,sandbox(),mem,cards,lambda msg,i:predict(m,msg)) for o,mem,cards in probes()]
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
