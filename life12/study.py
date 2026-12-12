from time import monotonic
from random import Random
from lineage.store import Store
from life11.study import decide,branches
from life10.world import language
from .prepare import sys,Path,read,save,paths,digest
from .world import cases,episode

SEEDS={'willow':1511,'alder':1523}


def features(m,lessons):
    from lineage.smollm import torch
    tok=m.tokenizer
    valid=[tok.encode(s,add_special_tokens=False) for s in language()]
    cache={}
    for a in lessons:
        for explained in (False,True):
            msg=a['messages'].copy()
            if explained:
                msg[0]=dict(role='system',content=msg[0]['content']+'\nPractice note: '+a['reason'])
            x=tok.apply_chat_template(msg,add_generation_prompt=True)
            ids=tok.encode(a['turn']['text'],add_special_tokens=False)
            key=tuple(x+ids)
            if key not in cache:
                assert len(key)<=1024 and ids in valid
                saved=[]
                hook=m.layer.register_forward_pre_hook(lambda layer,args,kwargs:saved.append((args,kwargs)),with_kwargs=True)
                try:
                    with torch.no_grad():
                        final=m.model.model(input_ids=torch.tensor([key[:-1]]),use_cache=False).last_hidden_state
                finally:
                    hook.remove()
                args,kwargs=saved[0]
                assert kwargs.get('past_key_values') is None
                choices=[]
                for i,t in enumerate(ids):
                    opts=branches(valid,ids[:i])
                    if len(opts)>1:
                        choices.append((len(x)+i-1,opts,opts.index(t)))
                cache[key]=(args,kwargs,choices,len(key),final.detach())
            yield cache[key]


def fit(m,bank,folder,k):
    from lineage.smollm import torch
    start=monotonic()
    m.layer.requires_grad_(True)
    rng=Random(SEEDS[k])
    opt=torch.optim.AdamW(m.layer.parameters(),lr=0.00012,weight_decay=0)
    losses=[]
    try:
        order=list(range(len(bank)))
        for epoch in range(12):
            rng.shuffle(order)
            for b in range(0,len(order),11):
                batch=order[b:b+11]
                opt.zero_grad()
                total=0
                for j in batch:
                    args,kwargs,choices,n,ref=bank[j]
                    out=m.layer(*args,**kwargs)
                    h=m.model.model.norm(out[0] if isinstance(out,tuple) else out)
                    if epoch==0 and b==0:
                        assert torch.allclose(h,ref,atol=1e-5)
                    loss=0
                    for pos,allowed,target in choices:
                        logits=m.model.lm_head.weight[allowed]@h[0,pos]
                        loss=loss-logits.log_softmax(0)[target]
                    (loss/len(batch)).backward()
                    total+=loss.item()
                torch.nn.utils.clip_grad_norm_(m.layer.parameters(),1,error_if_nonfinite=True)
                opt.step()
                losses.append(total/len(batch))
        file=folder/'foundation.pt'
        m._save(file)
        return dict(sha=Store(folder).keep_checkpoint(file),losses=losses,seed=SEEDS[k],
                    tokens=sum(x[3] for x in bank)*12,seconds=monotonic()-start)
    finally:
        m.layer.requires_grad_(False)


def run(root,split):
    from lineage.smollm import SmolLM
    m=SmolLM()
    m.model.eval()
    for k,parent in paths().items():
        folder=root/k
        folder.mkdir(exist_ok=True)
        if split=='dev' and not (folder/'fit.json').exists():
            m.validate(parent)
            start=monotonic()
            bank=list(features(m,read(root/'lessons.json')))
            seconds=monotonic()-start
            receipt=fit(m,bank,folder,k)
            del bank
            save(folder/'fit.json',dict(**receipt,features=seconds,parent=parent.name,lessons=digest(root/'lessons.json')))
            print(k,'trained',flush=True)
        sha=read(folder/'fit.json')['sha']
        for arm,path in [('parent',parent),('trained',Store(folder).checkpoint(sha))]:
            file=folder/f'{split}-{arm}.json'
            if file.exists():
                continue
            m.validate(path)
            cache={}
            def act(msg,i):
                key=str(msg)
                if key not in cache:
                    cache[key]=decide(m,msg)
                    assert cache[key]['seconds']<90
                return cache[key]
            rows=[episode(o,act) for o in cases(split)]
            save(file,dict(sha=path.name,episodes=rows))
            print(k,split,arm,flush=True)


if __name__=='__main__':
    root,split=Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        score(root)
    else:
        run(root,split)
