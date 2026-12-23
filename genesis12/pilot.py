"""Timing-only synthetic native-tool training pilot."""
from pathlib import Path
from time import perf_counter
from genesis11.model import load,attach,language,jepa,size
from .world import Case,initial,schema,desired
from .views import views
from autoresearch.runner import save


if __name__=="__main__":
    import torch
    t=perf_counter()
    m,tok=load()
    attach(m)
    c=Case("pilot",("red","blue","green"),"blue",False,"retrieved","Sort pilot. The label is blank.")
    chat,event=initial(c)
    prompt=tok.apply_chat_template(chat,tools=schema(c),enable_thinking=False,
                                  add_generation_prompt=True,tokenize=False)
    out={}
    for arm in ("language","jepa"):
        m.zero_grad(set_to_none=True)
        start=perf_counter()
        loss,n=language(m,tok,prompt,desired(c,event)+"<|im_end|>")
        loss.backward()
        if arm=="jepa":
            jepa(m,tok,*views(c,event)).backward()
        norm=torch.nn.utils.clip_grad_norm_([p for p in m.parameters() if p.requires_grad],1.,error_if_nonfinite=True)
        out[arm]=dict(seconds=perf_counter()-start,tokens=n,gradient=float(norm))
    root=Path("runs/GENESIS-12-pilot")
    root.mkdir(exist_ok=False)
    save(root/"pilot.json",dict(timings=out,parameters=size(m),seconds=perf_counter()-t))
    print(out,flush=True)
