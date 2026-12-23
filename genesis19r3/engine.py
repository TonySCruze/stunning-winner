from pathlib import Path
from time import perf_counter
from autoresearch.runner import save
from genesis19.world import jobs
from genesis19r2.engine import episode,probes,probe_states,memory
from .model import load_native
from .prepare import CHECKPOINT

def evaluate(root):
    t=perf_counter()
    model,tok,size=load_native(CHECKPOINT)
    memory()
    episodes=[episode(model,tok,j) for j in jobs("test")]
    checks=probes(model,tok,probe_states())
    save(root/"test.json",dict(size=size,episodes=episodes,probes=checks,
                              seconds=perf_counter()-t,peak_bytes=memory()))
