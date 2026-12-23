"""Timing-only inference on synthetic states."""
from pathlib import Path
from time import perf_counter
from .model import load,attach
from .world import make
from .interaction import interact,score
from autoresearch.runner import save

if __name__=="__main__":
    start=perf_counter()
    model,tok=load()
    attach(model)
    states=[make("pilot",["red","blue","green"],setting,kind,0)
            for setting in ("depot","library") for kind in ("missing","visible")]
    trace=interact(model,tok,states)
    metrics=score(states,trace)
    save(Path("runs/GENESIS-11-pilot/inference-eos.json"),
         dict(seconds=perf_counter()-start,metrics=metrics,trace=trace))
    print(metrics,flush=True)
