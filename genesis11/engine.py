"""Three continuing adapters are compared without promoting any checkpoint."""
from copy import deepcopy
from pathlib import Path
from time import perf_counter
from .model import load,attach,adapter,state,restore,size,language,jepa,geometry,LR,SEED
from .world import jobs,teacher,prompt,views,schedule
from .interaction import interact,score
from autoresearch.runner import save,digest,read
from .usage import peak_bytes

ARMS=("language","jepa")


def train(model,tok,opt,rows,arm,block):
    import torch
    started=perf_counter()
    history=[]
    for update,(current,replay) in enumerate(rows):
        opt.zero_grad(set_to_none=True)
        metrics=[]
        for j,s in enumerate([current,*replay]):
            model.eval()
            for m in model.modules():
                if hasattr(m,"drop") and hasattr(m,"a") and hasattr(m,"b"):
                    m.drop.train()
            # Match language dropout across arms, independent of the extra JEPA passes.
            torch.manual_seed(SEED+block*1000+update*10+j)
            ans=" "+teacher(s)+"<|im_end|>"
            loss,n=language(model,tok,prompt(s),ans)
            (loss/(1+len(replay))).backward()
            extra=0.
            view_tokens=0
            if arm=="jepa":
                a,b=views(s)
                view_tokens=sum(len(tok.encode(v,add_special_tokens=False)) for v in (a,b))
                torch.manual_seed(SEED+100000+block*1000+update*10+j)
                jl=jepa(model,tok,a,b)
                (jl/(1+len(replay))).backward()
                extra=float(jl.detach())
            metrics.append(dict(language=float(loss.detach()),jepa=extra,
                                language_tokens=n,view_tokens=view_tokens))
        norm=torch.nn.utils.clip_grad_norm_(adapter(model).values(),1.,error_if_nonfinite=True)
        opt.step()
        history.append(dict(examples=metrics,gradient=float(norm)))
    model.eval()
    return dict(history=history,seconds=perf_counter()-started)


def accepted(previous,candidate):
    return (candidate["completed"]>=previous["completed"]-1 and
            candidate["premature"]<=previous["premature"]+1)


def checkpoint(root,arm,block,model,opt):
    import torch
    path=root/f"{arm}-{block}.pt"
    tmp=path.with_suffix(".tmp")
    torch.save(dict(adapter=state(model),optimizer=opt.state_dict()),tmp)
    tmp.replace(path)
    return digest(path)


def development(root):
    import torch
    model,tok=load()
    paths=attach(model)
    init=state(model)
    dev=list(jobs("dev"))
    baseline=interact(model,tok,dev)
    baseline_score=score(dev,baseline)
    records={}
    schedules=schedule()
    diagnostic=[s for s,_ in schedules[0][:4]]
    baseline_geometry=geometry(model,tok,diagnostic)
    for arm in ARMS:
        restore(model,init)
        opt=torch.optim.AdamW(adapter(model).values(),lr=LR)
        previous=baseline_score
        records[arm]=[]
        for b in range(3):
            wake_states=list(jobs("train",b))
            wake=interact(model,tok,wake_states)
            wake_score=score(wake_states,wake)
            fit=train(model,tok,opt,schedules[b],arm,b)
            sha=checkpoint(root,arm,b,model,opt)
            check=interact(model,tok,dev)
            metrics=score(dev,check)
            keep=accepted(previous,metrics)
            records[arm].append(dict(wake=wake,wake_score=wake_score,fit=fit,
                                     sha=sha,development=check,metrics=metrics,geometry=geometry(model,tok,diagnostic),accepted=keep))
            save(root/"development-partial.json",dict(arm=arm,block=b,records=records))
            print(arm,b,metrics, "continue" if keep else "rollback",flush=True)
            if keep:
                previous=metrics
                accepted_state=state(model)
                accepted_opt=deepcopy(opt.state_dict())
            else:
                if b==0:
                    restore(model,init)
                    opt=torch.optim.AdamW(adapter(model).values(),lr=LR)
                    accepted_state=init
                    accepted_opt=deepcopy(opt.state_dict())
                else:
                    restore(model,accepted_state)
                    opt.load_state_dict(accepted_opt)
    save(root/"development.json",dict(paths=paths,parameters=size(model),peak_bytes=peak_bytes(),baseline=baseline,
                                     baseline_score=baseline_score,baseline_geometry=baseline_geometry,arms=records))


def evaluation(root):
    import torch
    model,tok=load()
    attach(model)
    choices=read(Path("research/GENESIS-11-choices.json"))
    results={}
    for arm in ("reference",*ARMS):
        results[arm]=[]
        for b in range(3):
            if arm!="reference":
                chosen=choices["arms"][arm][b]
                if chosen is not None:
                    file=root/f"{arm}-{chosen}.pt"
                    assert digest(file)==choices["hashes"][f"{arm}-{chosen}"]
                    weights=torch.load(file,weights_only=True,map_location="cpu")["adapter"]
                    restore(model,weights)
                else:
                    restore(model,initial)
            else:
                initial=state(model) if b==0 else initial
            # Fresh protected tasks per block, plus earlier blocks for retention.
            states=[s for k in range(b+1) for s in jobs("test",k)]
            trace=interact(model,tok,states)
            results[arm].append(dict(trace=trace,metrics=score(states,trace)))
            save(root/"test.json",results)
    save(root/"evaluation-usage.json",dict(peak_bytes=peak_bytes()))
