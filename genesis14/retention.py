"""Fresh retention probes for both preceding study interfaces."""
from genesis12.world import Case
from genesis12.interaction import probes,summarize
from .world import make
from .interaction import probe,probe_score


def old13(split):
    if split=="dev":
        items,bins=["platter","candle"],["silver","ivory","plum"]
    elif split=="test":
        items,bins=["vitrine","satchel"],["amber","jade","coral"]
    else:
        raise ValueError(split)
    scenarios=("both","no_type","no_rule","neither","inspected","confirmed")
    return [make(items[i%2],bins,0,i,sc,split=="test") for i,sc in enumerate(scenarios)]


def retention(split):
    groups=([("album",("west","east","north")),("vial",("south","bronze","aqua"))]
            if split=="dev" else
            [("poster",("scarlet","azure","maroon")),("urn",("pearl","bronze","gold"))])
    rows=[]
    for i,(item,bins) in enumerate(groups):
        target=bins[1]
        for kind in ("visible","missing","confirmed"):
            note=(f"The label assigns it to {target}." if kind!="missing" else "The label is blank.")
            user=(f"Check in the book {item}. Available shelves are {', '.join(bins)}. " if i
                  else f"Sort the parcel {item}. Available bins are {', '.join(bins)}. ")+note
            rows.append(Case(item,bins,target,bool(i),kind,user))
    return rows


def retain_probe(model,tok,cs):
    return probes(model,tok,cs)


def retain_score(cs,rec):
    return summarize(cs,rec)


def probe13(model,tok,js):
    return probe(model,tok,js)


def score13(js,rec):
    return probe_score(js,rec)
