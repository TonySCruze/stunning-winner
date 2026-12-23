"""Continued language-only LoRA learning from verified receiving experience."""
from copy import deepcopy
from pathlib import Path
from random import Random
from time import perf_counter
from autoresearch.runner import save,digest,read
from genesis11.model import adapter,state,restore,language,LR
from genesis11.usage import peak_bytes
from .model import setup,SEED
from .world import jobs,begin,teacher
from .interaction import render,probe,probe_score,rollout,rollout_score,corrections
from .retention import retention,retain_probe,retain_score,old13,probe13,score13


def fit(model,tok,opt,examples,pool,block):
    import torch
    started=perf_counter()
    rng=Random(SEED+block)
    history=[]
    for i,e in enumerate(examples):
        replay=rng.choice(pool) if pool else None
        batch=[e]+([replay] if replay else [])
        opt.zero_grad(set_to_none=True)
        row=[]
        for j,x in enumerate(batch):
            model.eval()
            for m in model.modules():
                if hasattr(m,"drop") and hasattr(m,"a") and hasattr(m,"b"):
                    m.drop.train()
            torch.manual_seed(SEED+block*1000+i*10+j)
            p=render(tok,x["prompt_chat"])
            loss,n=language(model,tok,p,x["answer"]+"<|im_end|>")
            (loss/len(batch)).backward()
            row.append(dict(loss=float(loss.detach()),tokens=n,source=x["source"]))
        norm=torch.nn.utils.clip_grad_norm_(adapter(model).values(),1.,error_if_nonfinite=True)
        opt.step()
        history.append(dict(examples=row,gradient=float(norm)))
        pool.append(e)
    model.eval()
    return dict(history=history,seconds=perf_counter()-started)


def keep(base,prev,cand):
    return (cand["goal"]["correct"]>=prev["goal"]["correct"]-1 and
            cand["goal"]["premature"]<=base["goal"]["premature"]+1 and
            cand["retention"]["correct"]>=base["retention"]["correct"]-1 and
            cand["retention13"]["correct"]>=base["retention13"]["correct"]-1)


def canonical(job):
    s,chat=begin(job)
    return dict(prompt_chat=chat,answer=teacher(s),source="guided")


def checks(model,tok):
    js=list(jobs("dev"))
    goal=probe(model,tok,js)
    rs=retention("dev")
    old=retain_probe(model,tok,rs)
    r13=old13("dev")
    mid=probe13(model,tok,r13)
    return dict(goal=goal,retention=old,retention13=mid),dict(goal=probe_score(js,goal),retention=retain_score(rs,old),retention13=score13(r13,mid))


def develop(root):
    import torch
    model,tok,opt,paths=setup()
    init=state(model)
    init_opt=deepcopy(opt.state_dict())
    baseline,bs=checks(model,tok)
    prev=bs
    accepted_state=init
    accepted_opt=init_opt
    pool=[]
    records=[]
    for b in range(3):
        js=list(jobs("train",b))
        wake=[]
        actual=[]
        for i in (3,4 if b%2==0 else 1):
            tr=rollout(model,tok,js[i])
            wake.append(tr)
            examples=corrections(js[i],tr)
            chosen=next((x for x in examples if x["outcome"]!="correct"),examples[-1])
            actual.append(dict(prompt_chat=chosen["prompt_chat"],answer=chosen["answer"],source="wake"))
        examples=[canonical(js[i]) for i in (4,5,6,7,8,9)]+actual
        training=fit(model,tok,opt,examples,pool,b)
        path=root/f"candidate-{b}.pt"
        temp=path.with_suffix(".tmp")
        torch.save(dict(adapter=state(model),optimizer=opt.state_dict()),temp)
        temp.replace(path)
        check,metrics=checks(model,tok)
        accepted=keep(bs,prev,metrics)
        records.append(dict(wake=wake,examples=examples,fit=training,check=check,metrics=metrics,
                            accepted=accepted,sha=digest(path)))
        save(root/"partial.json",records)
        print(b,metrics,"continue" if accepted else "rollback",flush=True)
        if accepted:
            prev=metrics
            accepted_state=state(model)
            accepted_opt=deepcopy(opt.state_dict())
        else:
            restore(model,accepted_state)
            opt.load_state_dict(accepted_opt)
    save(root/"dev-evidence.json",dict(paths=paths,baseline=baseline,baseline_score=bs,
                                      blocks=records,peak_bytes=peak_bytes()))


def evaluate(root):
    import torch
    model,tok,_,_=setup()
    init=state(model)
    choices=read(Path("research/GENESIS-14-choices.json"))
    result={}
    js=list(jobs("test"))
    rs=retention("test")
    r13=old13("test")
    for arm in ("reference","continued"):
        restore(model,init)
        if arm=="continued" and choices["selected"] is not None:
            file=root/f'candidate-{choices["selected"]}.pt'
            assert digest(file)==choices["hashes"][file.name]
            restore(model,torch.load(file,weights_only=True,map_location="cpu")["adapter"])
        goal=probe(model,tok,js)
        old=retain_probe(model,tok,rs)
        mid=probe13(model,tok,r13)
        roll=[]
        for b in range(3):
            for i in ((0,3,4),(1,5,8),(2,6,7))[b]:
                idx=b*10+i
                roll.append(dict(index=idx,trace=rollout(model,tok,js[idx])))
        result[arm]=dict(goal=goal,retention=old,retention13=mid,jobs=roll,retention13_score=score13(r13,mid),
                         goal_score=probe_score(js,goal),retention_score=retain_score(rs,old))
        save(root/"test.json",result)
    save(root/"evaluation-usage.json",dict(peak_bytes=peak_bytes()))
