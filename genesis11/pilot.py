"""Timing-only pilot on a synthetic training example. No study checkpoints."""
from pathlib import Path
from time import perf_counter
from .model import load, attach, language, jepa, adapter, size, SEED
from autoresearch.runner import save


def main():
    import torch
    root=Path("runs/GENESIS-11-pilot")
    root.mkdir(exist_ok=False)
    t=perf_counter()
    model,tok=load()
    paths=attach(model)
    setup=perf_counter()-t
    prompt="Sort the pilot parcel. Bins: red, blue. Label is blank.\nAction:"
    answer=" lookup pilot" + "<|im_end|>"
    views=("The pilot parcel has a blank label.", "parcel=pilot; label=blank")
    timings={}
    for arm in ("language","jepa"):
        model.zero_grad(set_to_none=True)
        torch.manual_seed(SEED)
        t=perf_counter()
        loss,n=language(model,tok,prompt,answer)
        loss.backward()
        if arm=="jepa":
            extra=jepa(model,tok,*views)
            extra.backward()
        norm=torch.nn.utils.clip_grad_norm_(adapter(model).values(),1.,error_if_nonfinite=True)
        timings[arm]=dict(seconds=perf_counter()-t,loss=float(loss.detach()),gradient=float(norm))
    result=dict(setup_seconds=setup, timings=timings,parameters=size(model),paths=paths,
                note="Timing only, no optimizer steps or protected cases.")
    save(root/"pilot.json",result)
    print(result["timings"],result["parameters"],flush=True)


if __name__=="__main__":
    main()
