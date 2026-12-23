"""Continued LoRA learning across varied task worlds."""
from copy import deepcopy
from pathlib import Path
from random import Random
from time import perf_counter
from autoresearch.runner import save,digest,read
from genesis11.model import adapter,state,restore,language
from genesis11.usage import peak_bytes
from .model import setup,SEED
from .world import jobs,PRACTICE,HOLDOUT,trajectory,goal
from .interaction import render,rollouts,rollout_score,corrections,goal_probes,goal_score
from .retention import anchors,probe as anchor_probe,score as anchor_score,example as anchor_example
from genesis15.interaction import render as legacy_render

CANONICAL=4


def by_world(js):
    return {w:[j for j in js if j.world==w] for w in dict.fromkeys(j.world for j in js)}


def guided(block):
    groups=by_world(list(jobs("train",block)))
    worlds=list(PRACTICE)
    out=[]
    for n,w in enumerate(worlds):
        j=groups[w][0]
        steps=trajectory(j)
        out.append(dict(**steps[(block+n)%len(steps)],source="guided"))
    j=groups[worlds[block%3]][1]
    steps=trajectory(j)
    out.append(dict(**steps[-1 if block%2 else 0],source="guided"))
    j=groups[worlds[(block+1)%3]][2]
    c,a=goal(j)
    out.append(dict(prompt_chat=c,answer=a,world="goal",source="goal"))
    out.append(anchor_example(anchors("train",block)[block]))
    return out


def wake_jobs(block):
    groups=by_world(list(jobs("train",block)))
    return [groups[PRACTICE[block%3]][4],groups[PRACTICE[(block+1)%3]][5]]


def render_example(tok,e):
    w=e["world"]
    if w=="legacy":
        return legacy_render(tok,e["prompt_chat"])
    return render(tok,e["prompt_chat"],w)


def fit(model,tok,opt,examples,pool,block):
    import torch
    start=perf_counter()
    rng=Random(SEED+block)
    history=[]
    for i,e in enumerate(examples):
        replay=rng.choice(pool) if pool else None
        batch=[e]+([replay] if replay else [])
        opt.zero_grad(set_to_none=True)
        rows=[]
        for j,x in enumerate(batch):
            model.eval()
            for m in model.modules():
                if hasattr(m,"drop") and hasattr(m,"a") and hasattr(m,"b"):
                    m.drop.train()
            torch.manual_seed(SEED+block*1000+i*10+j)
            p=render_example(tok,x)
            loss,n=language(model,tok,p,x["answer"]+"<|im_end|>")
            (loss/len(batch)).backward()
            rows.append(dict(loss=float(loss.detach()),tokens=n,source=x["source"]))
        norm=torch.nn.utils.clip_grad_norm_(adapter(model).values(),1.,error_if_nonfinite=True)
        opt.step()
        history.append(dict(examples=rows,gradient=float(norm)))
        pool.append(e)
    model.eval()
    return dict(history=history,seconds=perf_counter()-start)


def metrics(js,raw,rs):
    groups=by_world(js)
    gs=goal_score(js,raw["goals"])
    worlds={}
    for w,group in groups.items():
        rows=raw["rollouts"][w]["rows"]
        scored=[rollout_score(j,t) for j,t in zip(group,rows,strict=True)]
        worlds[w]=dict(completed=sum(x["completed"] for x in scored),
                       premature=sum(x["premature"] for x in scored),
                       errors=sum(x["errors"] for x in scored),jobs=len(group),
                       partial=sum(x["completed"] and t["rows"][-1]["text"].strip().lower().startswith("partial")
                                   for x,t in zip(scored,rows,strict=True)))
    old=anchor_score(rs,raw["retention"])
    return dict(worlds=worlds,goals=gs,goal_correct=sum(v.get("correct",0) for v in gs.values()),
                completed=sum(v["completed"] for v in worlds.values()),
                premature=sum(v["premature"] for v in worlds.values()),retention=old)


def checks(model,tok,split,include_holdout=False):
    js=list(jobs(split))
    if not include_holdout:
        js=[j for j in js if j.world in PRACTICE]
    groups=by_world(js)
    runs={w:rollouts(model,tok,g) for w,g in groups.items()}
    rs=anchors(split)
    raw=dict(rollouts=runs,goals=goal_probes(model,tok,js),retention=anchor_probe(model,tok,rs))
    return raw,metrics(js,raw,rs)


def keep(base,prev,cand):
    return (cand["completed"]>=prev["completed"]-1 and
            cand["goal_correct"]>=base["goal_correct"]-1 and
            cand["premature"]<=base["premature"]+1 and
            cand["retention"]["correct"]>=base["retention"]["correct"]-1)


def wake_examples(js,traces):
    out=[]
    for j,tr in zip(js,traces,strict=True):
        es=corrections(j,tr)
        e=next((x for x in es if x["outcome"]!="correct"),es[-1])
        out.append({k:e[k] for k in ("prompt_chat","answer","world")} | dict(source="wake"))
    return out


def develop(root):
    import torch
    model,tok,opt,paths=setup()
    init=state(model)
    init_opt=deepcopy(opt.state_dict())
    baseline,bs=checks(model,tok,"dev")
    prev=bs
    accepted_state=init
    accepted_opt=init_opt
    pool=[]
    blocks=[]
    for b in range(3):
        js=wake_jobs(b)
        wake=rollouts(model,tok,js)
        examples=guided(b)+wake_examples(js,wake["rows"])
        assert len(examples)==8
        training=fit(model,tok,opt,examples,pool,b)
        path=root/f"candidate-{b}.pt"
        temp=path.with_suffix(".tmp")
        torch.save(dict(adapter=state(model),optimizer=opt.state_dict()),temp)
        temp.replace(path)
        check,m=checks(model,tok,"dev")
        accepted=keep(bs,prev,m)
        blocks.append(dict(wake=wake,examples=examples,fit=training,check=check,metrics=m,
                           accepted=accepted,sha=digest(path)))
        save(root/"partial.json",blocks)
        print(b,m,"continue" if accepted else "rollback",flush=True)
        if accepted:
            prev=m
            accepted_state=state(model)
            accepted_opt=deepcopy(opt.state_dict())
        else:
            restore(model,accepted_state)
            opt.load_state_dict(accepted_opt)
    save(root/"dev-evidence.json",dict(paths=paths,baseline=baseline,baseline_score=bs,
                                      blocks=blocks,peak_bytes=peak_bytes()))


def evaluate(root):
    import torch
    model,tok,_,_=setup()
    init=state(model)
    choices=read(Path("research/GENESIS-18-choices.json"))
    result={}
    for arm in ("reference","parent","continued"):
        restore(model,init)
        if arm=="reference":
            from .model import BASE15,SHA15
            assert digest(BASE15)==SHA15
            restore(model,torch.load(BASE15,weights_only=True,map_location="cpu")["adapter"])
        if arm=="continued" and choices["selected"] is not None:
            p=root/f'candidate-{choices["selected"]}.pt'
            assert digest(p)==choices["hashes"][p.name]
            restore(model,torch.load(p,weights_only=True,map_location="cpu")["adapter"])
        raw,m=checks(model,tok,"test",True)
        result[arm]=dict(raw=raw,metrics=m)
        save(root/"test.json",result)
    save(root/"evaluation-usage.json",dict(peak_bytes=peak_bytes()))
