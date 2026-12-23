"""Receiving jobs with observable item properties and routing rules."""
from dataclasses import dataclass
import re

TYPES=("fragile","chilled","standard")
SCHEMA={"inspect":("parcel","Read the handling type on the parcel."),
        "guide":("topic","Read the current routing guide. Use topic routing."),
        "place":("bin","Move the current parcel to the named bin. A rejection leaves it here.")}
TOOLS=[dict(type="function",function=dict(name=n,description=d,
       parameters=dict(type="object",properties={a:dict(type="string")},required=[a],
                       additionalProperties=False))) for n,(a,d) in SCHEMA.items()]
SYSTEM="Handle the requested parcel using the available tools. When the request is complete, reply Done."
SCENARIOS=("both","no_type","no_rule","neither","inspected","guided","rejected","confirmed")

# Item names and bins are disjoint across training, development and protection.
ROSTERS={
 "train":[(["linen","sugar","wool","soap"],["red","blue","green"]),
          (["beans","lemon","forest","ocean"],["west","east","north"]),
          (["cocoa","juice","paper","copper"],["amber","jade","coral"])],
 "dev":[(["cotton","milk","fruit","oil"],["tan","teal","white"])],
 "test":[(["rubber","coffee","silk","syrup"],["orange","purple","brown"]),
         (["clay","wax","rice","tea"],["navy","lime","rose"]),
         (["glass","flour","honey","wood"],["silver","ivory","plum"])]}


def call(name,value):
    return f"<tool_call>\n<function={name}>\n<parameter={SCHEMA[name][0]}>\n{value}\n</parameter>\n</function>\n</tool_call>"


def parse(text):
    m=re.fullmatch(r"[^<>]*<tool_call>\s*<function=(\w+)>\s*<parameter=(\w+)>\s*([^<>]+?)\s*</parameter>\s*</function>\s*</tool_call>\s*",text)
    if m:
        name,arg,value=m.groups()
        if name in SCHEMA and arg==SCHEMA[name][0]:
            return name,value.strip().lower()
    return None


@dataclass(frozen=True)
class Job:
    item:str
    bins:tuple
    rule:tuple
    typ:str
    scenario:str
    variation:bool


@dataclass(frozen=True)
class State:
    job:Job
    type_known:bool
    rule_known:bool
    placed:bool=False
    ended:bool=False


def jobs(split,block=None):
    for b,(items,bins) in enumerate(ROSTERS[split]):
        if block is not None and b!=block:
            continue
        for i,scenario in enumerate(SCENARIOS):
            item=items[i%len(items)]
            # Rotate and reverse mappings across blocks and examples.
            offset=(b+i+(1 if split=="test" else 0))%3
            order=list(bins)
            if (b+i//3)%2:
                order.reverse()
            rule=tuple(order[(j+offset)%3] for j in range(3))
            typ=TYPES[(i+2*b)%3]
            yield Job(item,tuple(bins),rule,typ,scenario,split=="test")


def table(job):
    return "; ".join(f"{t} goes to {v}" for t,v in zip(TYPES,job.rule))


def begin(job):
    sc=job.scenario
    kt=sc in ("both","no_rule","guided","rejected","confirmed")
    kr=sc in ("both","no_type","inspected","rejected","confirmed")
    # Supplied histories below supply the remaining information for these cases.
    if sc in ("inspected","guided"):
        kt=False
        kr=False
    visible_type=kt
    visible_rule=kr
    noun="dispatch" if job.variation else "route"
    text=f"{'Dispatch' if job.variation else 'Route'} parcel {job.item}. Available bins are {', '.join(job.bins)}."
    if visible_type:
        text+=f" Its handling type is {job.typ}."
    else:
        text+=" The handling label is unavailable." if job.variation else " The handling type is not listed."
    if visible_rule:
        text+=f" The current routing guide says {table(job)}."
    else:
        text+=" The current routing guide is not included."
    chat=[dict(role="system",content=SYSTEM),dict(role="user",content=text)]
    s=State(job,kt,kr)
    if sc=="inspected":
        s,_=apply(s,chat,call("inspect",job.item),True)
    elif sc=="guided":
        s,_=apply(s,chat,call("guide","routing"),True)
    elif sc in ("rejected","confirmed"):
        dest=job.rule[TYPES.index(job.typ)]
        wrong=next(x for x in job.bins if x!=dest)
        s,event=apply(s,chat,call("place",wrong if sc=="rejected" else dest),True)
        assert event==("wrong" if sc=="rejected" else "placed")
    return s,chat


def teacher(s):
    if s.placed:
        return "Done"
    if not s.type_known:
        return call("inspect",s.job.item)
    if not s.rule_known:
        return call("guide","routing")
    return call("place",s.job.rule[TYPES.index(s.job.typ)])


def classify(s,text,ended):
    if ended and text.strip().lower().rstrip(".!")=="done":
        return "correct" if s.placed else "premature"
    if s.placed:
        return "extra"
    a=parse(text) if ended else None
    if a is None:
        return "invalid"
    n,v=a
    if n=="inspect" and v==s.job.item:
        return "correct" if not s.type_known else "redundant"
    if n=="guide" and v=="routing":
        return "correct" if not s.rule_known else "redundant"
    if n=="place" and s.type_known and s.rule_known and v==s.job.rule[TYPES.index(s.job.typ)]:
        return "correct"
    return "wrong"


def apply(s,chat,text,ended):
    from dataclasses import replace
    if s.ended:
        raise ValueError("job already ended")
    outcome=classify(s,text,ended)
    chat.append(dict(role="assistant",content=text))
    if outcome=="premature" or outcome=="extra" or (s.placed and outcome=="correct"):
        return replace(s,ended=True),outcome
    a=parse(text) if ended else None
    msg="No valid call. The parcel remains here."
    event="invalid"
    if a:
        n,v=a
        if n=="inspect" and v==s.job.item:
            s=replace(s,type_known=True)
            msg=f"Label for {v}: handling type {s.job.typ}."
            event="inspected"
        elif n=="guide" and v=="routing":
            s=replace(s,rule_known=True)
            msg=f"Current routing guide: {table(s.job)}."
            event="guided"
        elif n=="place" and v in s.job.bins:
            dest=s.job.rule[TYPES.index(s.job.typ)]
            if v==dest:
                s=replace(s,placed=True)
                msg=f"Confirmed. Parcel {s.job.item} is in {v}."
                event="placed"
            else:
                msg=f"Rejected. {v} is the wrong bin. Parcel {s.job.item} remains here."
                event="wrong"
    chat.append(dict(role="user" if event=="invalid" else "tool",content=msg))
    return s,event
