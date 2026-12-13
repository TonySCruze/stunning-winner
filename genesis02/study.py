from .prepare import *
from genesis01.founder import restore
from time import monotonic
from random import Random


def generate(torch,m,tok,split):
    rows=[]
    start=monotonic()
    samples=list(cases(split))
    tok.padding_side='left'
    tok.pad_token=tok.eos_token
    for i in range(0,len(samples),4):
        chunk=samples[i:i+4]
        prompts=[render(tok,'chat',c['user']) for c in chunk]
        x=tok(prompts,padding=True,return_tensors='pt',add_special_tokens=False)
        with torch.inference_mode():
            out=m.generate(**x,do_sample=False,max_new_tokens=16,eos_token_id=tok.eos_token_id,pad_token_id=tok.eos_token_id)
        for c,p,y in zip(chunk,prompts,out,strict=True):
            ids=y[x.input_ids.size(1):].tolist()
            limit=tok.eos_token_id not in ids
            if not limit:
                ids=ids[:ids.index(tok.eos_token_id)+1]
            rows.append(dict(case=c,prompt=p,ids=ids,output=tok.decode(ids,skip_special_tokens=True),
                             limit=limit,tokens=len(tok.encode(p,add_special_tokens=False))+len(ids)))
    return dict(rows=rows,seconds=monotonic()-start)


def encode(tok,c):
    prompt=render(tok,'chat',c['user'])
    x=tok.encode(prompt,add_special_tokens=False)
    assert x==tok.apply_chat_template([dict(role='user',content=c['user'])],add_generation_prompt=True)
    y=tok.encode(c['answer'],add_special_tokens=False)+[tok.eos_token_id]
    assert tok.decode(y[:-1])==c['answer'] and len(x+y)<=128
    return x+y[:-1],[(len(x)-1+i,t) for i,t in enumerate(y)]


def develop(root,torch,m,tok):
    from sequence5.study import rest_hash
    from naturalstudy.study import state_hash
    layer=m.model.layers[-1]
    fixed=rest_hash(m,layer)
    base=state_hash(layer)
    bank=[encode(tok,c) for c in cases('train')]
    layer.requires_grad_(True)
    opt=torch.optim.AdamW(layer.parameters(),lr=5e-5,weight_decay=0)
    rng=Random(SEED)
    for e in (1,2):
        dest=root/f'epoch{e}.json'
        if dest.exists():
            raise RuntimeError('Preserve completed fit. No silent re-training.')
        order=list(range(len(bank)))
        rng.shuffle(order)
        losses=[]
        start=monotonic()
        for b in range(0,len(order),8):
            batch=[bank[j] for j in order[b:b+8]]
            width=max(len(x) for x,_ in batch)
            ids=torch.tensor([x+[tok.eos_token_id]*(width-len(x)) for x,_ in batch])
            # Right padding follows every supervised position in causal attention.
            opt.zero_grad(set_to_none=True)
            hidden=m.model(input_ids=ids,use_cache=False).last_hidden_state
            positions=[(i,pos,t) for i,(_,ys) in enumerate(batch) for pos,t in ys]
            a,p,t=torch.tensor(positions).T
            loss=torch.nn.functional.cross_entropy(m.lm_head(hidden[a,p]),t)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(layer.parameters(),1,error_if_nonfinite=True)
            opt.step()
            losses.append(loss.item())
        seconds=monotonic()-start
        assert rest_hash(m,layer)==fixed and state_hash(layer)!=base
        file=root/f'epoch{e}.pt'
        torch.save(layer.state_dict(),file)
        save(dest,dict(epoch=e,order=order,losses=losses,fit_seconds=seconds,sha=digest(file),layer=state_hash(layer),
                       frozen=fixed,base=base,trainable=sum(p.numel() for p in layer.parameters()),
                       inputs=sum(len(x)+1 for x,_ in bank),supervised=sum(len(y) for _,y in bank),
                       **generate(torch,m,tok,'dev')))
        print('epoch',e,flush=True)


def test(root,torch,m,tok):
    from sequence5.study import rest_hash
    from naturalstudy.study import state_hash
    lock=read(Path('research/GENESIS-02-choices.json'))
    layer=m.model.layers[-1]
    assert state_hash(layer)==lock['base'] and rest_hash(m,layer)==lock['frozen']
    for arm in ('parent','branch'):
        if arm=='branch':
            path=root/lock['file']
            assert digest(path)==lock['sha']
            layer.load_state_dict(torch.load(path,map_location='cpu',weights_only=True))
            assert state_hash(layer)==lock['layer']
        dest=root/f'{arm}.json'
        if not dest.exists():
            save(dest,dict(layer=state_hash(layer),**generate(torch,m,tok,'test')))
            print(arm,flush=True)


if __name__=='__main__':
    root,split=Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        score(root)
    else:
        from sequence5.study import torch
        torch.set_num_threads(2)
        torch.manual_seed(SEED)
        torch.use_deterministic_algorithms(True)
        founder,tok,m=restore()
        assert founder['arm']=='360M-Instruct-chat' and read(root/'meta.json')==validate()
        (develop if split=='dev' else test)(root,torch,m,tok)
