from time import perf_counter
from autoresearch.runner import save
from genesis19r2.engine import probe_states,probe_outcome,memory
from genesis19r2.model import predict
from genesis19r3.model import load_native
from .prepare import meta,CHECKPOINT

def evaluate(root):
    start=perf_counter()
    m=meta()
    model,tok,size=load_native(CHECKPOINT)
    memory()
    states=probe_states()
    out=[]
    for i in m["indices"]:
        row=states[i]
        r=predict(model,tok,row["chat"])
        r.update(outcome=probe_outcome(row,r),index=i)
        out.append(r)
        save(root/"test.json",dict(rows=out,size=size,seconds=perf_counter()-start,peak_bytes=memory()))
        print("Held-out state",len(out),"/",len(m["indices"]),flush=True)
