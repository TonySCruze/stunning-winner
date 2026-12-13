from time import monotonic
from random import Random
from lineage.store import Store
from life11.study import branches
import json
from .library import language
from .prepare import sys,Path,read,save,paths,digest
from .world import SEEDS,day_orders,live_day,replay,episode
from .lessons import nightly,practice,sandbox
from .prepare import origin,parent
from life03.study import objective




def decide(m,msg):
    from lineage.smollm import torch
    start=monotonic()
    tok=m.tokenizer
    paths=[tok.encode(s,add_special_tokens=False) for s in language()]
    x=tok.apply_chat_template(msg,add_generation_prompt=True)
    ids=[]
    masks=[]
    compute=0
    past=None
    used=0
    with torch.inference_mode():
        while allowed:=branches(paths,ids):
            if len(allowed)==1:
                ids.append(allowed[0])
                continue
            y=torch.tensor([(x+ids)[used:]])
            used+=y.numel()
            compute+=y.numel()
            out=m.model.model(input_ids=y,past_key_values=past,use_cache=True)
            past=out.past_key_values
            hidden=out.last_hidden_state
            logits=m.model.lm_head(hidden[0,-1])
            probs=logits.softmax(0)
            if not masks:
                tokens={json.loads(raw)['name']:path[len(ids)] for raw,path in zip(language(),paths)}
                assert len(set(tokens.values()))==len(allowed)==7
                tool_probs={k:float(probs[i]/probs[allowed].sum()) for k,i in tokens.items()}
            chosen=allowed[int(logits[allowed].argmax())]
            masks.append(dict(position=len(ids),allowed=allowed,chosen=chosen,top=int(logits.argmax()),
                              mass=float(probs[allowed].sum()),prob=float(probs[chosen])))
            ids.append(chosen)
    text=tok.decode(ids)
    assert text in language() and masks
    return dict(tool_probs=tool_probs,text=text,ids=ids,input_tokens=len(x),generated_tokens=len(ids),compute=compute,
                masks=masks,forced=len(ids)-len(masks),prefix='',seconds=monotonic()-start)



def features(m,lessons):
    from lineage.smollm import torch
    tok=m.tokenizer
    valid=[tok.encode(s,add_special_tokens=False) for s in language()]
    cache={}
    for a in lessons:
        msg=a["messages"]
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
        yield (*cache[key],a.get('success',True))


def fit(m,bank,folder,k,day):
    from lineage.smollm import torch
    start=monotonic()
    m.layer.requires_grad_(True)
    rng=Random(SEEDS[k]+day)
    epochs=10 if day==52 else 6
    opt=torch.optim.AdamW(m.layer.parameters(),lr=0.00012 if day==52 else 0.00007,weight_decay=0)
    losses=[]
    try:
        order=list(range(len(bank)))
        for epoch in range(epochs):
            rng.shuffle(order)
            for b in range(0,len(order),12):
                batch=order[b:b+12]
                opt.zero_grad()
                total=0
                for j in batch:
                    args,kwargs,choices,n,ref,success=bank[j]
                    out=m.layer(*args,**kwargs)
                    h=m.model.model.norm(out[0] if isinstance(out,tuple) else out)
                    if epoch==0 and b==0 and (day>52 or k=='willow'):
                        assert torch.allclose(h,ref,atol=1e-5)
                    loss=0
                    for pos,allowed,target in choices:
                        logits=m.model.lm_head.weight[allowed]@h[0,pos]
                        loss=loss-logits.log_softmax(0)[target]
                    loss=objective(torch,-loss.double(),success)
                    (loss/len(batch)).backward()
                    total+=loss.item()
                torch.nn.utils.clip_grad_norm_(m.layer.parameters(),1,error_if_nonfinite=True)
                opt.step()
                losses.append(total/len(batch))
        file=folder/'latest.pt'
        m._save(file)
        return dict(sha=Store(folder).keep_checkpoint(file),losses=losses,seed=SEEDS[k]+day,epochs=epochs,
                    tokens=sum(x[3] for x in bank)*epochs,seconds=monotonic()-start)
    finally:
        m.layer.requires_grad_(False)


def predict(m,msg):
    t=decide(m,msg)
    assert t['seconds']<90
    return t


def develop(m,root,k,shared):
    folder=root/k
    folder.mkdir(exist_ok=True)
    info=origin(k)
    assert info==read(root/f'{k}.json')
    state=info['state']
    cards=info['cards']
    path=parent(k)
    for day in range(52,57):
        receipt=folder/f'fit{day}.json'
        file=root/'lessons.json' if day==52 else folder/f'day{day}.json'
        if not receipt.exists():
            m.validate(path)
            if day==52 and not (folder/'benchmark.json').exists():
                from naturalio.runtime import generator
                msg=read(file)[16]['messages']
                save(folder/'benchmark.json',dict(prompt=m.tokenizer.apply_chat_template(msg,tokenize=False,add_generation_prompt=True),turn=generator(m)(msg,False)))
            if day>52 and not file.exists():
                save(file,live_day(state,cards,lambda msg,i:predict(m,msg)))
            start=monotonic()
            if day==52:
                if not shared:
                    shared.update(bank=list(features(m,read(file))),fixed=m.fixed)
                assert m.fixed==shared['fixed']
                bank=shared['bank']
            else:
                row=read(file)
                replay(state,cards,row)
                bank=list(features(m,nightly(row)))
            seconds=monotonic()-start
            result=fit(m,bank,folder,k,day)
            save(receipt,dict(**result,parent=path.name,journal=digest(file),features=seconds,examples=len(bank)))
        fitrow=read(receipt)
        assert fitrow['parent']==path.name and fitrow['journal']==digest(file)
        path=Store(folder).checkpoint(fitrow['sha'])
        if day>52:
            state=replay(state,cards,read(file))
        save(folder/'active.json',dict(sha=path.name,state=state,cards=cards))
        print(k,day,flush=True)


def probes(cards,stage):
    if stage>52:
        for o in day_orders(cards,stage):
            yield dict(o,day=stage+1,lead='Kindly'),[], 'test'
    if stage<56:
        for o in day_orders(cards,stage+1):
            yield dict(o,day=stage+2,lead='Kindly'),[], 'test'
    if stage in (52,56):
        from .world import campus
        other=campus(1821)
        for kind in ('direct','dated','team','stamp','plant'):
            for i in (0,3):
                o,mem=practice(other,80,kind,i)
                yield dict(o,lead='Kindly'),mem,'transfer'


def test(m,root,k):
    from .world import campus
    folder=root/k
    locks=read(Path('research/LIFE-14-choices.json'))[k]
    cards=origin(k)['cards']
    for stage,sha in enumerate(locks['hashes'],52):
        file=folder/f'test{stage}.json'
        if file.exists():
            continue
        m.validate(Store(folder).checkpoint(sha))
        rows=[]
        for o,mem,mode in probes(cards,stage):
            source=campus(1821) if mode=='transfer' else cards
            rows.append(episode(o,sandbox(),mem,source,lambda msg,i:predict(m,msg),mode))
        save(file,dict(sha=sha,episodes=rows))
        print(k,stage,flush=True)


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
