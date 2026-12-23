"""Fresh GENESIS-15-style recovery probes for rehearsal and retention."""
from genesis14.world import make
from genesis15.world import begin
from genesis15.interaction import predict,probe_score


def anchors(split,block=0):
    if split=="train":
        items=(("lantern","saddle"),("vase","pitcher"),("blanket","tray"))[block]
        bins=(("tan","teal","white"),("mint","black","peach"),("gold","gray","pink"))[block]
    elif split=="dev":
        items=("porcelain","sundial")
        bins=("ochre","cream","slate")
    else:
        items=("sextant","tambourine")
        bins=("crimson","cerulean","sepia")
    scenarios=("bad_inspect","bad_guide","bad_place","missing_place","bad_bin","confirmed")
    return [make(items[i%2],bins,0,i,sc,split=="test") for i,sc in enumerate(scenarios)]


def probe(model,tok,js):
    from time import perf_counter
    start=perf_counter()
    return dict(rows=predict(model,tok,[begin(j) for j in js]),seconds=perf_counter()-start)


def score(js,record):
    return probe_score(js,record)


def example(job):
    from genesis15.world import teacher
    s,c=begin(job)
    return dict(prompt_chat=c,answer=teacher(s),world="legacy",source="retention")
