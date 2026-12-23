from pathlib import Path
from random import Random
from time import perf_counter
from autoresearch.runner import save,read,digest
from genesis11.model import adapter,state,restore,language
from genesis11.usage import peak_bytes
from .model import load,render,predict,TRAIN,ARMS,SEED
from .world import jobs,begin,advance,teacher,trajectory,training

RAM_LIMIT=int(9.5*1024**3)

def memory():
    n=peak_bytes()
    if n>RAM_LIMIT:
        raise MemoryError(f"Peak working set {n} exceeds {RAM_LIMIT}")
    return n

def episode(model,tok,j):
    s,c=begin(j)
    rows=[]
    for _ in range(7):
        r=predict(model,tok,c)
        outcome=advance(s,c,r["text"],r["ended"])
        rows.append(dict(**r,outcome=outcome))
        if s.ended:
            break
    return dict(rows=rows,completed=s.ended and s.confirmed,
                premature=rows[-1]["outcome"]=="premature")

def probe_states():
    out=[]
    for j in jobs("test"):
        steps=trajectory(j)
        for i in sorted({0,len(steps)-1}):
            out.append(dict(job=j,step=i,chat=steps[i]["chat"]))
    return out

def probe_outcome(row,r):
    from copy import deepcopy
    s,c=begin(row["job"])
    for m in row["chat"][2:]:
        if m["role"]=="assistant":
            advance(s,c,m["content"])
    return advance(deepcopy(s),[],r["text"],r["ended"])

def probes(model,tok,rows):
    out=[]
    for row in rows:
        r=predict(model,tok,row["chat"])
        outcome=probe_outcome(row,r)
        out.append(dict(**r,outcome=outcome,world=row["job"].world,step=row["step"]))
    return out

def dev_probes():
    return [dict(job=j,step=0,chat=begin(j)[1]) for j in jobs("dev")]

def train(root,arm):
    import torch
    start=perf_counter()
    model,tok,size=load(arm,training=True)
    memory()
    opt=torch.optim.AdamW(adapter(model).values(),lr=1e-4)
    pool=[]
    rng=Random(SEED)
    history=[]
    examples=training()
    for i,e in enumerate(examples):
        batch=[e]+([rng.choice(pool)] if pool else [])
        opt.zero_grad(set_to_none=True)
        losses=[]
        for k,x in enumerate(batch):
            model.train()
            torch.manual_seed(SEED+i*10+k)
            loss,n=language(model,tok,render(tok,x["chat"]),x["answer"]+"<|im_end|>")
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite loss")
            (loss/len(batch)).backward()
            losses.append(dict(loss=float(loss.detach()),tokens=n))
        norm=torch.nn.utils.clip_grad_norm_(adapter(model).values(),1,error_if_nonfinite=True)
        opt.step()
        pool.append(e)
        history.append(dict(losses=losses,gradient=float(norm)))
        print(arm,i+1,"/",len(examples),"loss",round(losses[0]["loss"],3),flush=True)
        memory()
    model.eval()
    p=root/(arm+".pt")
    temp=p.with_suffix(".tmp")
    torch.save(dict(adapter=state(model),optimizer=opt.state_dict()),temp)
    temp.replace(p)
    checks=probes(model,tok,dev_probes())
    return dict(size=size,history=history,seconds=perf_counter()-start,
                peak_bytes=memory(),sha=digest(p),development=checks)

def develop(root):
    out={}
    for arm in TRAIN:
        out[arm]=train(root,arm)
        save(root/"training.json",out)
        from .model import release
        release()

def evaluate(root):
    import gc
    from .model import release
    choices=read(Path("research/GENESIS-19R2-choices.json"))
    out={}
    for arm in ARMS:
        checkpoint=root/(arm+".pt") if arm in TRAIN else None
        if checkpoint:
            assert digest(checkpoint)==choices["hashes"][checkpoint.name]
        model,tok,size=load(arm,checkpoint)
        memory()
        t=perf_counter()
        js=jobs("test")
        runs=[episode(model,tok,j) for j in js]
        checks=probes(model,tok,probe_states())
        out[arm]=dict(size=size,episodes=runs,probes=checks,seconds=perf_counter()-t,peak_bytes=memory())
        save(root/"test.json",out)
        del model,tok
        release()
        gc.collect()
        print(arm,"evaluation complete",flush=True)
