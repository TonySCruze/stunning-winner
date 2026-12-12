import sys,time
from pathlib import Path
from autoresearch.runner import read,save
from .prepare import inputs,SEEDS


def prompts(log,swap):
    for n,d in enumerate(log):
        o=d['order']
        for i,a in enumerate(d['attempts']):
            if swap and i:
                continue
            msg=[m.copy() for m in a['messages']]
            if swap:
                lines=msg[0]['content'].splitlines()
                lines[1]=lines[1].replace(': east.',': TEMP.').replace(': west.',': east.').replace(': TEMP.',': west.')
                msg[0]['content']='\n'.join(lines)
                assert msg!=a['messages']
            room=o['roster'][o['team']]
            yield dict(n=n,retry=i,room=({'east':'west','west':'east'}[room] if swap else room),
                       messages=msg,prefix=a['turn']['ids'][:3],length=a['turn']['input_tokens'])


def measure(m,k,swap):
    from lineage.smollm import torch
    log,paths=inputs(k)
    tok=m.tokenizer
    cases=list(prompts(log,swap))
    ids=[tok.encode(' '+s,add_special_tokens=False) for s in ['east','west']]
    assert all(len(s)==1 for s in ids)
    east,west=[s[0] for s in ids]
    m.model.eval()
    m.validate(paths[0])
    cache=[]
    reference=[]
    start=time.monotonic()
    with torch.inference_mode():
        hook=m.layer.register_forward_pre_hook(lambda mod,args,kwargs:cache.append((args,kwargs)),with_kwargs=True)
        try:
            for c in cases:
                x=tok.apply_chat_template(c['messages'],add_generation_prompt=True)
                assert len(x)==c['length']
                prefix=c['prefix']
                for s,v in zip(['east','west'],ids):
                    assert tok.encode(tok.decode(prefix)+' '+s,add_special_tokens=False)==prefix+v
                y=torch.tensor([x+prefix])
                hidden=m.model.model(input_ids=y,use_cache=False).last_hidden_state
                reference.append(m.model.lm_head(hidden[0,-1]))
        finally:
            hook.remove()
        assert len(cache)==len(cases)
        rows=[]
        for j,path in enumerate(paths):
            if j:
                m.validate(path)
            scores=[]
            for i,(args,kwargs) in enumerate(cache):
                result=m.layer(*args,**kwargs)
                if isinstance(result,tuple):
                    result=result[0]
                logits=m.model.lm_head(m.model.model.norm(result)[0,-1])
                if not j:
                    torch.testing.assert_close(logits,reference[i])
                p=logits.double().softmax(0)
                scores.append(dict(east=p[east].item(),west=p[west].item(),top=int(p.argmax()),
                                   top_p=p.max().item(),margin=float(logits[east]-logits[west])))
            rows.append(scores)
    return dict(cases=cases,rows=rows,east=east,west=west,seconds=time.monotonic()-start,
                parameters=sum(p.numel() for p in m.model.parameters()),trainable=sum(p.numel() for p in m.layer.parameters()))


if __name__=='__main__':
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=='verify':
        from .score import score
        score(root)
    else:
        from lineage.smollm import SmolLM
        m=SmolLM()
        for k in SEEDS:
            path=root/f'{k}-{phase}.json'
            if not path.exists():
                save(path,measure(m,k,phase=='test'))
            print(k,phase,flush=True)
