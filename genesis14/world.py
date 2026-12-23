"""Receiving states with paired evidence and missing-information contrasts."""
from genesis13.world import Job,State,TYPES,teacher,call,classify,table,TOOLS,parse,SCHEMA
from genesis13.world import apply as native_apply

SCENARIOS=("both","no_type","no_rule","neither","inspected","guided",
           "inspected_guided","guided_inspected","rejected","confirmed")

ROSTERS={
    "train":[(["basket","lantern","ribbon","saddle"],["tan","teal","white"]),
             (["vase","cushion","journal","pitcher"],["mint","black","peach"]),
             (["blanket","teapot","scarf","tray"],["gold","gray","pink"])],
    "dev":[(["mosaic","kettle","stool","mirror"],["red","blue","green"])],
    "test":[(["tureen","shawl","cabinet","pendant"],["orange","purple","brown"]),
            (["folio","vessel","rug","frame"],["navy","lime","rose"]),
            (["chime","stencil","statue","doily"],["silver","ivory","plum"])]
}


def make(item,bins,block,index,scenario,variation=False):
    order=list(bins)
    if (block+index//3)%2:
        order.reverse()
    offset=(block+index+int(variation))%3
    rule=tuple(order[(j+offset)%3] for j in range(3))
    return Job(item,tuple(bins),rule,TYPES[(index+2*block)%3],scenario,variation)


def jobs(split,block=None):
    for b,(items,bins) in enumerate(ROSTERS[split]):
        if block is not None and b!=block:
            continue
        for i,scenario in enumerate(SCENARIOS):
            yield make(items[i%len(items)],bins,b,i,scenario,split=="test")


def apply(s,chat,text,ended):
    # Placement requires both observed evidence sources, even if a guess is lucky.
    action=parse(text) if ended else None
    if not s.ended and not s.placed and action and action[0]=="place" and not (s.type_known and s.rule_known):
        chat.append(dict(role="assistant",content=text))
        chat.append(dict(role="tool",content=f"Rejected. Required handling type or routing guide is missing. Parcel {s.job.item} remains here."))
        return s,"missing"
    return native_apply(s,chat,text,ended)


def begin(job):
    sc=job.scenario
    if sc not in SCENARIOS:
        raise ValueError(sc)
    kt=sc in ("both","no_rule","rejected","confirmed")
    kr=sc in ("both","no_type","rejected","confirmed")
    text=f"{'Dispatch' if job.variation else 'Route'} parcel {job.item}. Available bins are {', '.join(job.bins)}."
    text+=(f" Its handling type is {job.typ}." if kt else (" The handling label is unavailable." if job.variation else " The handling type is not listed."))
    text+=(f" The current routing guide says {table(job)}." if kr else
           " The current routing guide is not included.")
    chat=[dict(role="system",content="Handle the requested parcel using the available tools. When the request is complete, reply Done."),
          dict(role="user",content=text)]
    s=State(job,kt,kr)
    sequences={
        "inspected":("inspect",), "guided":("guide",),
        "inspected_guided":("inspect","guide"),
        "guided_inspected":("guide","inspect"),
    }
    for name in sequences.get(sc,()):
        s,event=apply(s,chat,call(name,job.item if name=="inspect" else "routing"),True)
        assert event in ("inspected","guided")
    if sc in ("rejected","confirmed"):
        dest=job.rule[TYPES.index(job.typ)]
        wrong=next(x for x in job.bins if x!=dest)
        s,event=apply(s,chat,call("place",wrong if sc=="rejected" else dest),True)
        assert event==("wrong" if sc=="rejected" else "placed")
    return s,chat
