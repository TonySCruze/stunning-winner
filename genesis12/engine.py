"""Two matched continuing adapters, with development-only continuation decisions."""
from copy import deepcopy
from time import perf_counter
from genesis11.model import load,attach,state,restore,adapter,size,language,jepa,embedding,LR
from genesis11.usage import peak_bytes
from genesis05.train import call
from autoresearch.runner import save,read,digest
from .world import cases,initial,desired
from .views import views
from .interaction import probes,summarize,render,rollout
from pathlib import Path
from random import Random

SEED=4012
ARMS=("language","jepa")


def schedule():
    rng=Random(SEED)
    seen=[]
    blocks=[]
    for b in range(3):
        rows=[]
        for c in cases("train",b):
            completion_group=c.kind in ("visible","retrieved","confirmed")
            if completion_group != (c.library==bool(b%2)):
                continue
            rows.append((c,rng.choice(seen) if seen else None))
            seen.append(c)
        blocks.append(rows)
    return blocks


def train(model,tok,opt,rows,arm,block):
    import torch
    start=perf_counter()
    history=[]
    for update,(current,replay) in enumerate(rows):
        opt.zero_grad(set_to_none=True)
        metrics=[]
        for j,c in enumerate([current]+([replay] if replay else [])):
            chat,event=initial(c)
            p=render(tok,chat,c)
            answer=desired(c,event)
            if answer!="Done":
                # desired already contains the native call
                assert answer.startswith("<tool_call>")
            model.eval()
            for m in model.modules():
                if hasattr(m,"drop") and hasattr(m,"a") and hasattr(m,"b"):
                    m.drop.train()
            torch.manual_seed(SEED+block*1000+update*10+j)
            loss,n=language(model,tok,p,answer+"<|im_end|>")
            count=1+int(replay is not None)
            (loss/count).backward()
            extra=0.
            vn=0
            if arm=="jepa":
                a,b=views(c,event)
                vn=sum(len(tok.encode(v,add_special_tokens=False)) for v in (a,b))
                torch.manual_seed(SEED+100000+block*1000+update*10+j)
                jl=jepa(model,tok,a,b)
                (jl/count).backward()
                extra=float(jl.detach())
            metrics.append(dict(language=float(loss.detach()),jepa=extra,language_tokens=n,view_tokens=vn))
        norm=torch.nn.utils.clip_grad_norm_(adapter(model).values(),1.,error_if_nonfinite=True)
        opt.step()
        history.append(dict(examples=metrics,gradient=float(norm)))
    model.eval()
    return dict(history=history,seconds=perf_counter()-start)


def keep(old,new):
    return (new["correct"]>=old["correct"]-1 and new["premature"]<=old["premature"]+1
            and new["extra"]<=old["extra"]+1)


def geometry(model,tok):
    import torch
    cs=list(cases("dev"))[:6]
    pairs=[views(c,initial(c)[1]) for c in cs]
    model.eval()
    with torch.no_grad():
        a=torch.nn.functional.normalize(torch.cat([embedding(model,tok,x) for x,_ in pairs]),dim=-1)
        b=torch.nn.functional.normalize(torch.cat([embedding(model,tok,y) for _,y in pairs]),dim=-1)
        sim=a@b.T
        n=len(pairs)
        return dict(matched=float(sim.diag().mean()),mismatched=float((sim.sum()-sim.diag().sum())/(n*(n-1))),
                    spread=float((1-a@a.T).sum()/(n*(n-1))))


def setup():
    import torch
    model,tok=load()
    torch.manual_seed(SEED)
    paths=attach(model)
    return model,tok,paths


def develop(root):
    import torch
    model,tok,paths=setup()
    init=state(model)
    dev=list(cases("dev"))
    baseline=probes(model,tok,dev)
    bs=summarize(dev,baseline)
    bg=geometry(model,tok)
    records={}
    for arm in ARMS:
        restore(model,init)
        opt=torch.optim.AdamW(adapter(model).values(),lr=LR)
        previous=bs
        accepted_state=init
        accepted_opt=deepcopy(opt.state_dict())
        records[arm]=[]
        for b,rows in enumerate(schedule()):
            train_cases=[c for c,_ in rows]
            wake=probes(model,tok,train_cases)
            fit=train(model,tok,opt,rows,arm,b)
            path=root/f"{arm}-{b}.pt"
            import torch
            tmp=path.with_suffix(".tmp")
            torch.save(dict(adapter=state(model),optimizer=opt.state_dict()),tmp)
            tmp.replace(path)
            check=probes(model,tok,dev)
            metrics=summarize(dev,check)
            accepted=keep(previous,metrics)
            records[arm].append(dict(wake=wake,wake_score=summarize(train_cases,wake),fit=fit,
                sha=digest(path),development=check,metrics=metrics,geometry=geometry(model,tok),accepted=accepted))
            save(root/"partial.json",records)
            print(arm,b,metrics,"continue" if accepted else "rollback",flush=True)
            if accepted:
                previous=metrics
                accepted_state=state(model)
                accepted_opt=deepcopy(opt.state_dict())
            else:
                restore(model,accepted_state)
                opt.load_state_dict(accepted_opt)
    save(root/"dev-evidence.json",dict(paths=paths,parameters=size(model),baseline=baseline,
         baseline_score=bs,baseline_geometry=bg,arms=records,peak_bytes=peak_bytes()))


def evaluate(root):
    import torch
    model,tok,_=setup()
    init=state(model)
    choices=read(Path("research/GENESIS-12-choices.json"))
    cs=list(cases("test"))
    result={}
    for arm in ("reference",*ARMS):
        if arm!="reference" and choices["selected"][arm] is not None:
            path=root/f'{arm}-{choices["selected"][arm]}.pt'
            assert digest(path)==choices["hashes"][path.name]
            restore(model,torch.load(path,weights_only=True,map_location="cpu")["adapter"])
        else:
            restore(model,init)
        check=probes(model,tok,cs)
        # Two fresh requests per block, one per setting. Rotate starting conditions.
        jobs=[]
        for b in range(3):
            for setting in (False,True):
                kind=("visible","missing","rejected")[(b+int(setting))%3]
                idx=next(i for i,c in enumerate(cs) if c.library==setting and c.kind==kind
                         and c.item in [x[0] for x in __import__("genesis12.world",fromlist=["TEST"]).TEST[b]])
                jobs.append(dict(index=idx,result=rollout(model,tok,cs[idx],check["rows"][idx])))
        result[arm]=dict(probes=check,metrics=summarize(cs,check),jobs=jobs)
        save(root/"test.json",result)
    save(root/"evaluation-usage.json",dict(peak_bytes=peak_bytes()))
