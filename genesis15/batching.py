"""Development-only comparison of serial and batched greedy generation."""
from time import perf_counter
from .world import jobs,begin
from .interaction import BATCH,predict,rollouts,rollout_score


def signature(row):
    return tuple(row[k] for k in ("text","ended","tokens","inputs","prompt","outcome"))


def compare(record):
    js=list(jobs("dev"))[:8]
    for key in ("probe2","probe4"):
        assert len(record[key]["rows"])==len(js)
    probe_equal=all(signature(a)==signature(b) for a,b in
                    zip(record["probe2"]["rows"],record["probe4"]["rows"],strict=True))
    rollout_equal=True
    for j,a,b in zip((js[0],js[2]),record["serial"],record["batched"],strict=True):
        rollout_score(j,a)
        rollout_score(j,b)
        rollout_equal &= (a["completed"]==b["completed"] and a["premature"]==b["premature"] and
                          [signature(r) for r in a["rows"]]==[signature(r) for r in b["rows"]])
    return bool(probe_equal and rollout_equal)


def benchmark(model,tok):
    js=list(jobs("dev"))[:8]
    result={}
    for size in (2,BATCH):
        start=perf_counter()
        rows=predict(model,tok,[begin(j) for j in js],size)
        result[f"probe{size}"]=dict(rows=rows,seconds=perf_counter()-start)
    for key,size in (("serial",1),("batched",BATCH)):
        start=perf_counter()
        traces=rollouts(model,tok,[js[0],js[2]],size)
        result[key]=traces
        result[key+"_seconds"]=perf_counter()-start
    result["equivalent"]=compare(result)
    return result
