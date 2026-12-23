"""Timing-only synthetic experience. No optimizer step or study cases."""
from pathlib import Path
from time import perf_counter
from .model import setup,language
from .world import Job,begin,teacher
from .interaction import render,predict
from autoresearch.runner import save


if __name__=="__main__":
    import torch
    start=perf_counter()
    model,tok,opt,_=setup()
    j=Job("pilot",("red","blue","green"),("red","blue","green"),"fragile","neither",False)
    s,chat=begin(j)
    p=render(tok,chat)
    t=perf_counter()
    loss,n=language(model,tok,p,teacher(s)+"<|im_end|>")
    loss.backward()
    norm=torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad],1.,error_if_nonfinite=True)
    train=perf_counter()-t
    model.zero_grad(set_to_none=True)
    t=perf_counter()
    rows=predict(model,tok,[(s,chat),(s,chat)])
    infer=perf_counter()-t
    root=Path("runs/GENESIS-13-pilot")
    root.mkdir(exist_ok=False)
    save(root/"pilot.json",dict(train_seconds=train,inference_seconds=infer,tokens=n,
        gradient=float(norm),seconds=perf_counter()-start,rows=rows))
    print(train,infer,n,flush=True)
