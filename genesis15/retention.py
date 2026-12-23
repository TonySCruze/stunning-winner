"""Fresh earlier-interface probes, with the same inference batching as the goal."""
from genesis14.world import make,begin as begin14
from genesis14.interaction import probe_score as score14
from genesis12.world import Case,initial,decision
from genesis12.interaction import render as render12,summarize
from .interaction import predict,generate


def old14(split):
    items,bins=(["thistle","copperpot"],["azure","cream","maroon"]) if split=="dev" else (
               ["garnet","bunting"],["saffron","lavender","bronze"])
    return [make(items[i%2],bins,0,i,sc,split=="test") for i,sc in enumerate(
            ("both","no_type","no_rule","neither","inspected","guided"))]


def probe14(model,tok,js):
    from time import perf_counter
    start=perf_counter()
    rows=predict(model,tok,[begin14(j) for j in js])
    return dict(rows=rows,seconds=perf_counter()-start)


def retention12(split):
    groups=([("bookend",("west","east","north")),("urnlet",("south","bronze","aqua"))]
            if split=="dev" else
            [("placard",("scarlet","azure","maroon")),("chalice",("pearl","bronze","gold"))])
    rows=[]
    for i,(item,bins) in enumerate(groups):
        target=bins[1]
        for kind in ("visible","missing","confirmed"):
            note=f"The label assigns it to {target}." if kind!="missing" else "The label is blank."
            user=(f"Check in the book {item}. Available shelves are {', '.join(bins)}. " if i
                  else f"Sort the parcel {item}. Available bins are {', '.join(bins)}. ")+note
            rows.append(Case(item,bins,target,bool(i),kind,user))
    return rows


def probe12(model,tok,cs):
    from time import perf_counter
    start=perf_counter()
    contexts=[initial(c) for c in cs]
    rows=generate(model,tok,[render12(tok,chat,c) for c,(chat,_) in zip(cs,contexts,strict=True)])
    for c,(_,event),row in zip(cs,contexts,rows,strict=True):
        row["outcome"]=decision(c,event,row["text"],row["ended"])
    return dict(rows=rows,seconds=perf_counter()-start)
