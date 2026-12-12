from pathlib import Path
import sys,json
from autoresearch.runner import read,save
from lineage.store import digest,Store
from .prepare import SEEDS,origin,parent
from .prepare import orders,resolve
from .cases import probes
from .world import live_day,replay,messages,fade,summary
from .world import invoke
from .neural import decide,train


def develop(m,root,k):
    from naturalio.runtime import generator
    folder=root/k
    folder.mkdir(exist_ok=True)
    meta=origin(k)
    assert meta==read(root/f'{k}.json')
    state=meta['state']
    path=parent(k)
    for o in orders(k):
        o=resolve(o,state)
        day=o['day']
        journal=folder/f'day{day}.json'
        receipt=folder/f'fit{day}.json'
        if not receipt.exists():
            m.validate(path)
            m.model.eval()
            bench=folder/'benchmark.json'
            if day==45 and not bench.exists():
                msg=messages(o,fade(state['memory'],45),[])
                t=generator(m)(msg,False)
                save(bench,dict(messages=msg,turn=t,result=invoke(t['text'],state['stock'].copy(),fade(state['memory'],45),o)))
            if not journal.exists():
                save(journal,live_day(o,state,lambda msg:decide(m,msg)))
            row=read(journal)
            replay(o,state,row)
            assert all(a['turn']['seconds']<90 for a in row['attempts'])
            save(receipt,dict(parent=path.name,journal=digest(journal),**train(m,row,folder)))
        fit=read(receipt)
        assert fit['parent']==path.name and fit['journal']==digest(journal)
        state=replay(o,state,read(journal))
        path=Store(folder).checkpoint(fit['sha'])
        save(folder/'active.json',dict(sha=path.name,state=state))
        print(k,day,flush=True)


def test(m,root,k):
    folder=root/k
    folder.mkdir(exist_ok=True)
    if k=='base':
        m.layer.load_state_dict(m.original)
    else:
        lock=read(Path('research/LIFE-10-choices.json'))[k]
        m.validate(Store(folder).checkpoint(lock['hashes'][-1]))
    m.model.eval()
    file=folder/'test.json'
    rows=read(file) if file.exists() else []
    cache={}
    def act(msg):
        key=json.dumps(msg)
        if key not in cache:
            cache[key]=decide(m,msg)
        return cache[key]
    for i,c in enumerate(probes()):
        if i<len(rows):
            replay(c['order'],c['state'],rows[i])
            for a in rows[i]['attempts']:
                cache[json.dumps(a['messages'])]=a['turn']
            continue
        rows.append(live_day(c['order'],c['state'],act))
        save(file,rows)


if __name__=='__main__':
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=='verify':
        from .score import score
        score(root)
    else:
        from lineage.smollm import SmolLM,torch
        m=SmolLM()
        assert sum(p.numel() for p in m.layer.parameters())==3540096
        if phase=='test':
            test(m,root,'base')
        for k in SEEDS:
            torch.manual_seed(SEEDS[k])
            {'dev':develop,'test':test}[phase](m,root,k)
