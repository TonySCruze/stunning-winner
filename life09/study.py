from pathlib import Path
import sys,json
from autoresearch.runner import read,save
from lineage.store import digest,Store
from .prepare import SEEDS,origin,parent
from .prepare import orders
from .cases import probes
from life08.world import live_day,replay,messages,fade,summary
from life08.tools import invoke
from life08.neural import decide,train


def develop(m,root,k):
    from naturalio.runtime import generator
    folder=root/k
    folder.mkdir(exist_ok=True)
    meta=origin(k)
    assert meta==read(root/f'{k}.json')
    state=meta['state']
    path=parent(k)
    for o in orders(k):
        day=o['day']
        journal=folder/f'day{day}.json'
        receipt=folder/f'fit{day}.json'
        if not receipt.exists():
            m.validate(path)
            m.model.eval()
            bench=folder/'benchmark.json'
            if day==37 and not bench.exists():
                msg=messages(o,[summary(e,37) for e in fade(state['memory'],37)],None)
                t=generator(m)(msg,False)
                save(bench,dict(messages=msg,turn=t,result=invoke(t['text'],state['stock'].copy())))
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
    lock=read(Path('research/LIFE-09-choices.json'))[k]
    m.validate(Store(folder).checkpoint(lock['hashes'][-1]))
    m.model.eval()
    file=folder/'test.json'
    rows=read(file) if file.exists() else []
    cache={}
    for i,c in enumerate(probes()):
        key=json.dumps(c['messages'])
        if i<len(rows):
            assert rows[i]['case']==c
            cache[key]=rows[i]['turn']
            continue
        if key not in cache:
            cache[key]=decide(m,c['messages'])
        turn=cache[key]
        rows.append(dict(case=c,turn=turn,result=invoke(turn['text'],dict(ink=1,paper=1))))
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
        for k in SEEDS:
            torch.manual_seed(SEEDS[k])
            {'dev':develop,'test':test}[phase](m,root,k)
