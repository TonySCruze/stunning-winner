from pathlib import Path
import sys,time
from autoresearch.runner import read,save
from lineage.store import Store,digest
from .prepare import origin,SEEDS
from .world import orders,day,replay,SNAPS,DAYS


def objective(torch,logp,success):
    return -logp if success else -torch.log(-torch.expm1(logp.clamp(max=-1e-7)))


def consolidate(m,record,folder):
    from lineage.smollm import torch
    start=time.monotonic()
    m.layer.requires_grad_(True)
    trace=[]
    try:
        opt=torch.optim.AdamW(m.layer.parameters(),lr=.00003,weight_decay=0)
        opt.zero_grad()
        for a in record['attempts']:
            x=m.tokenizer.apply_chat_template(a['messages'],add_generation_prompt=True,return_tensors='pt')
            y=torch.tensor([a['turn']['ids']])
            ids=torch.cat([x,y],dim=1)
            assert x.numel()==a['turn']['input_tokens'] and ids.numel()<=1024
            logits=m.model(input_ids=ids[:,:-1],use_cache=False).logits[:,x.numel()-1:]
            logp=logits.log_softmax(-1).gather(-1,y.unsqueeze(-1)).sum().double()
            loss=objective(torch,logp,a['done'])
            (loss/len(record['attempts'])).backward()
            trace.append(dict(tokens=ids.numel(),success=a['done'],logp=logp.item(),loss=loss.item()))
        norm=torch.nn.utils.clip_grad_norm_(m.layer.parameters(),1,error_if_nonfinite=True)
        opt.step()
        out=folder/'daily.pt'
        m._save(out)
        return dict(exposures=trace,seconds=time.monotonic()-start,norm=norm.item(),sha=Store(folder).keep_checkpoint(out))
    finally:
        m.layer.requires_grad_(False)


def develop(m,root,k):
    from life.study import live
    path,meta=origin(k)
    assert meta==read(root/f'{k}.json')
    folder=root/k
    folder.mkdir(exist_ok=True)
    stock,prev=meta['stock'],meta['previous']
    for n,o in enumerate(orders(k),1):
        journal=folder/f'day{n}.json'
        receipt=folder/f'fit{n}.json'
        if not journal.exists():
            save(journal,day(o,stock,prev,live(m,path)))
        row=read(journal)
        stock=replay(o,stock,prev,row)
        assert all(a['turn']['seconds']<60 for a in row['attempts'])
        if not receipt.exists():
            m.validate(path)
            m.model.eval()
            save(receipt,dict(parent=path.name,journal=digest(journal),**consolidate(m,row,folder)))
        fit=read(receipt)
        assert fit['parent']==path.name and fit['journal']==digest(journal)
        path=Store(folder).checkpoint(fit['sha'])
        prev=row
        print(k,n,flush=True)
    decide=live(m,origin(k)[0])
    for n in range(1,DAYS+1):
        file=folder/f'shadow{n}.json'
        if not file.exists():
            save(file,[decide(a['messages']) for a in read(folder/f'day{n}.json')['attempts']])


def test(m,root,k):
    from life.study import live,QUESTIONS
    from naturalio.runtime import context
    path,meta=origin(k)
    folder=root/k
    lock=read(Path('research/LIFE-03-choices.json'))[k]
    for n in SNAPS:
        file=folder/f'test{n}.json'
        if file.exists():
            continue
        checkpoint=Store(folder).checkpoint(lock['hashes'][n]) if n else path
        decide=live(m,checkpoint)
        log=[]
        stock=meta['stock']
        for o in orders(k,True):
            row=day(o,stock,None,decide)
            log.append(row)
            stock=row['attempts'][-1]['after']
        probes={key:decide([dict(role='system',content=context(k.title(),True,live=True)),dict(role='user',content=q)]) for key,q in QUESTIONS.items()}
        save(file,dict(sha=checkpoint.name,log=log,probes=probes))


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
