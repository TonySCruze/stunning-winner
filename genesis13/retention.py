"""Fresh GENESIS-12-style retention probes, never used for training."""
from genesis12.world import Case,cases
from genesis12.interaction import probes,summarize


def retention(split):
    if split=="dev":
        return list(cases("dev"))[:6]
    rows=[]
    for i,(item,bins) in enumerate([("velvet",("gold","jade","pearl")),
                                    ("marble",("rose","silver","ivory"))]):
        target=bins[1]
        for kind in ("visible","missing","confirmed"):
            note=(f"The label assigns it to {target}." if kind in ("visible","confirmed")
                  else "The label is blank.")
            user=(f"Check in the book {item}. Available shelves are {', '.join(bins)}. " if i
                  else f"Sort the parcel {item}. Available bins are {', '.join(bins)}. ")+note
            rows.append(Case(item,bins,target,bool(i),kind,user))
    return rows


def retain_probe(model,tok,cs):
    return probes(model,tok,cs)


def retain_score(cs,rec):
    return summarize(cs,rec)
