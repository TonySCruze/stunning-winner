from time import monotonic
from life14.study import features,predict
from life14.world import campus,episode
from .train import fit
from .prepare import SEEDS,sys,Path,Store,read,save,parent,prior,origin,digest
from .campus import live_day,replay,batches,practice,sandbox


def develop(m,root,k,shared):
    folder=root/k
    folder.mkdir(exist_ok=True)
    meta=origin(k)
    assert meta==read(root/f'{k}.json')
    state=meta['state']
    cards=meta['cards']
    log=prior(k)
    paths={'foundation':parent(k)}
    for day in range(56,61):
        file=root/'lessons.json' if day==56 else folder/f'day{day}.json'
        if day>56:
            if not file.exists():
                m.validate(paths['replay'])
                save(file,live_day(state,cards,lambda msg,i:predict(m,msg)))
            row=read(file)
            state=replay(state,cards,row)
            log.append(row)
            sets=batches(log,k)
        else:
            sets={'foundation':read(file)}
        for arm,rows in sets.items():
            path=paths[arm]
            receipt=folder/f'{arm}{day}.json'
            if not receipt.exists():
                m.validate(path)
                start=monotonic()
                if day==56:
                    if not shared:
                        shared.update(bank=list(features(m,rows)),fixed=m.fixed)
                    assert shared['fixed']==m.fixed
                    bank=shared['bank']
                else:
                    bank=list(features(m,rows))
                seconds=monotonic()-start
                f=fit(m,bank,folder,k,day)
                save(receipt,dict(**f,parent=path.name,journal=digest(file),features=seconds,examples=len(rows)))
            r=read(receipt)
            assert r['parent']==path.name and r['journal']==digest(file)
            paths[arm]=Store(folder).checkpoint(r['sha'])
        if day==56:
            paths['recent']=paths['replay']=paths['foundation']
        save(folder/'active.json',dict(sha=paths['replay'].name,state=state,cards=cards))
        print(k,day,flush=True)


def probes():
    cards=campus(2017)
    for kind in ('direct','dated','team','stamp','plant'):
        for i in (range(4) if kind=='plant' else (1,2)):
            o,mem=practice(cards,89,kind,i)
            yield dict(o,lead='Kindly'),mem,cards


def test(m,root,k):
    folder=root/k
    locks=read(Path('research/LIFE-15-choices.json'))[k]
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
        shared={}
        for k in SEEDS:
            if split=='dev':
                develop(m,root,k,shared)
            else:
                test(m,root,k)
