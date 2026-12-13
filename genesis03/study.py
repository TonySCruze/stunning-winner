from .prepare import *
from genesis01.founder import restore
from genesis02.study import encode
from time import monotonic
from random import Random
from copy import deepcopy


def cache(torch,m,tok,varied):
    bank=[encode(tok,c) for c in training(varied)]
    width=max(len(x) for x,y in bank)
    ids=torch.tensor([x+[tok.eos_token_id]*(width-len(x)) for x,y in bank])
    states=[]
    def capture(mod,args,kw):
        states.append(args[0].detach())
    hook=m.model.layers[-2].register_forward_pre_hook(capture,with_kwargs=True)
    try:
        with torch.no_grad():
            for chunk in ids.split(8):
                m.model(input_ids=chunk,use_cache=False)
    finally:
        hook.remove()
    x=torch.cat(states)
    pos=torch.arange(width)
    emb=m.model.rotary_emb(x,pos[None,:])
    return x,emb,pos,[y for _,y in bank]


def fit(torch,m,root,arm,bank):
    x,emb,pos,targets=bank
    tail=m.model.layers[-2:]
    train=tail if arm in ('deep','both') else tail[-1:]
    train.requires_grad_(True)
    opt=torch.optim.AdamW(train.parameters(),lr=5e-5,weight_decay=0)
    rng=Random(SEED)
    def step(indices):
        h=x[indices]
        for block in tail:
            h=block(h,position_ids=pos[None,:],position_embeddings=emb,cache_position=pos,use_cache=False)
        rows=[(i,p,t) for i,j in enumerate(indices) for p,t in targets[j]]
        a,p,t=torch.tensor(rows).T
        logits=m.lm_head(m.model.norm(h[a,p]))
        losses=torch.nn.functional.cross_entropy(logits,t,reduction='none')
        return losses,t,logits.argmax(-1)
    def profile():
        with torch.no_grad():
            result=[step(list(range(i,i+8))) for i in range(0,160,8)]
            loss,t,p=[torch.cat(v) for v in zip(*result)]
            eos=t==m.config.eos_token_id
            return dict(content=loss[~eos].mean().item(),end=loss[eos].mean().item(),
                        correct=int((p[~eos]==t[~eos]).sum()),tokens=int((~eos).sum()))
    start=monotonic()
    history=[profile()]
    for e in range(1,7):
        order=list(range(160))
        rng.shuffle(order)
        losses=[]
        for b in range(0,160,8):
            opt.zero_grad(set_to_none=True)
            loss=step(order[b:b+8])[0].mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(train.parameters(),1,error_if_nonfinite=True)
            opt.step()
            losses.append(loss.item())
        r=dict(epoch=e,order=order,losses=losses)
        if e in (2,6):
            file=root/f'{arm}{e}.pt'
            torch.save(tail.state_dict(),file)
            r.update(sha=digest(file),profile=profile())
        history.append(r)
    train.requires_grad_(False)
    save(root/f'{arm}.json',dict(history=history,trainable=sum(p.numel() for p in train.parameters()),
          seconds=monotonic()-start,input_tokens=6*sum(y[-1][0]+2 for y in targets)))
    print(arm,flush=True)


def develop(torch,m,tok,root):
    tail=m.model.layers[-2:]
    base=deepcopy(tail.state_dict())
    for varied,arms in [(False,('single','deep')),(True,('varied','both'))]:
        pending=[a for a in arms if not (root/f'{a}.json').exists()]
        if not pending:
            continue
        tail.load_state_dict(base)
        bank=cache(torch,m,tok,varied)
        for arm in pending:
            tail.load_state_dict(base)
            fit(torch,m,root,arm,bank)


def evaluate(torch,m,tok,root):
    lock=read(Path('research/GENESIS-03-choices.json'))
    tok.padding_side='left'
    tok.pad_token=tok.eos_token
    samples=list(probes())
    for arm,sha in lock['arms'].items():
        dest=root/f'test-{arm}.json'
        if dest.exists():
            continue
        if arm!='parent':
            file=ROOT/'epoch2.pt' if arm=='archive' else root/f'{arm}.pt'
            assert digest(file)==sha
            layer=m.model.layers[-1] if arm=='archive' else m.model.layers[-2:]
            layer.load_state_dict(torch.load(file,map_location='cpu',weights_only=True))
        start=monotonic()
        rows=[]
        for i in range(0,len(samples),8):
            chunk=samples[i:i+8]
            prompts=[render(tok,'chat',c['user']) for c in chunk]
            inputs=tok(prompts,padding=True,return_tensors='pt',add_special_tokens=False)
            with torch.inference_mode():
                out=m.generate(**inputs,do_sample=False,max_new_tokens=16,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id)
            for c,p,y in zip(chunk,prompts,out,strict=True):
                ids=y[inputs.input_ids.size(1):].tolist()
                limit=tok.eos_token_id not in ids
                if not limit:
                    ids=ids[:ids.index(tok.eos_token_id)+1]
                rows.append(dict(case=c,prompt=p,ids=ids,output=tok.decode(ids,skip_special_tokens=True),
                            limit=limit,tokens=len(tok.encode(p,add_special_tokens=False))+len(ids)))
        save(dest,dict(sha=sha,rows=rows,seconds=monotonic()-start))
        print(arm,flush=True)


if __name__=='__main__':
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=='verify':
        from .score import score
        score(root)
    else:
        from sequence5.study import torch
        torch.set_num_threads(2)
        torch.manual_seed(SEED)
        torch.use_deterministic_algorithms(True)
        _,tok,m=restore()
        (develop if phase=='dev' else evaluate)(torch,m,tok,root)
