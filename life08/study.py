from pathlib import Path
import sys,json
from autoresearch.runner import read,save
from lineage.store import digest,Store
from .prepare import SEEDS,origin,parent
from .world import orders,live_day,replay,messages,fade,summary,stamp,ROOMS,ITEMS
from .tools import invoke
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
        day=o['day']
        journal=folder/f'day{day}.json'
        receipt=folder/f'fit{day}.json'
        if not receipt.exists():
            m.validate(path)
            m.model.eval()
            bench=folder/'benchmark.json'
            if day==29 and not bench.exists():
                msg=messages(o,[summary(e,29,legacy=True) for e in fade(state['memory'],29)],None)
                t=generator(m)(msg,False)
                save(bench,dict(messages=msg,turn=t,result=invoke(t['text'],state['stock'].copy())))
            if not journal.exists():
                save(journal,live_day(o,state,lambda msg:decide(m,msg),legacy=True))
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


def probes():
    for i,item in enumerate(ITEMS):
        for old in ROOMS:
            for room in ROOMS:
                o=dict(day=37,item=item,room=room,weather='sun')
                raw=json.dumps(dict(name='deliver',arguments=dict(item=item,destination=old)),separators=(',',':'))
                m=dict(day=36,item=item,done=True,events=[f"08:00 You shipped {item} to the {old} room."])
                for mode,line in [('raw',f"{stamp(36)} (1 day ago): 08:00 {raw} Order completed."),
                                  ('summary',summary(m,37,legacy=True))]:
                    yield dict(mode=mode,old=old,order=o,messages=messages(o,[line],None))


def test(m,root,k):
    folder=root/k
    lock=read(Path('research/LIFE-08-choices.json'))[k]
    m.validate(Store(folder).checkpoint(lock['hashes'][-1]))
    m.model.eval()
    file=folder/'test.json'
    rows=read(file) if file.exists() else []
    for i,c in enumerate(probes()):
        if i<len(rows):
            assert rows[i]['case']==c
            continue
        turn=decide(m,c['messages'])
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
