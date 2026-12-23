"""Small evidence-driven tasks with a held-out review world."""
from dataclasses import dataclass,field
from copy import deepcopy
import re

FIELDS={"route":("label","route"),"stock":("count","threshold"),
        "convert":("rate",),"review":("value","limit")}
PRACTICE=("route","stock","convert")
NAMES=("amber","birch","cedar","dawn","elm","fern","gale","hazel",
       "iris","jade","kelp","lime","moss","north","opal","pine",
       "quartz","reed","sage","teal","umber","vale","wren","yarrow")
@dataclass(frozen=True)
class Job:
    world:str
    name:str
    facts:dict
    given:tuple
    missing:str|None
    confirmed:bool
    op:str

@dataclass
class State:
    job:Job
    known:dict=field(default_factory=dict)
    read:set=field(default_factory=set)
    confirmed:bool=False
    ended:bool=False

def job(w,i):
    if w=="route":
        facts=dict(label=("fragile","chilled","standard")[i%3],
                   route=("east","west","north","south")[(i*3+i//3)%4])
    elif w=="stock":
        facts=dict(count=4+i%7,threshold=7+i%4)
    elif w=="convert":
        facts=dict(rate=2+i%5,count=2+i%4)
    else:
        facts=dict(value=4+i%7,limit=6+i%4)
    fs=FIELDS[w]
    missing=fs[-1] if i%6==3 else None
    given=fs if i%6==0 else (fs[0],) if i%6 in (1,4,5) else ()
    if missing in given:
        given=tuple(f for f in given if f!=missing)
    confirmed=w!="convert" and i%6==5
    return Job(w,NAMES[i],facts,tuple(given),missing,confirmed,"above" if i%2 else "below")

def jobs(split):
    if split=="train":
        return [job(w,i) for w in PRACTICE for i in range(6)]
    if split=="dev":
        return [job(w,i) for w in PRACTICE for i in (6,7)]
    if split=="test":
        return [job(w,16) for w in PRACTICE]+[job("review",i) for i in (18,19,20,21)]
    raise ValueError(split)

def begin(j):
    fs=FIELDS[j.world]
    if j.world=="route":
        text=f"Route parcel {j.name} to the lane for its label."
    elif j.world=="stock":
        text=f"Check stock {j.name}. Mark reorder if count is below threshold, otherwise sufficient."
    elif j.world=="convert":
        text=f"Convert {j.facts['count']} {j.name} to items."
    else:
        relation="exceeds" if j.op=="above" else "is below"
        text=f"Review entry {j.name}. Mark review if value {relation} limit, otherwise accept."
    if j.world=="route":
        text+=" Use the current routing table."
    for f in j.given:
        text+=f" {f} is {j.facts[f]}."
    if j.world=="convert":
        text+=f" The count is {j.facts['count']}."
    if j.confirmed:
        text+=" The requested marking is already confirmed."
    s=State(j,{f:j.facts[f] for f in j.given},confirmed=j.confirmed)
    chat=[dict(role="system",content="Choose one action per turn. Use read FIELD for missing facts, set VALUE to record a result, Done after confirmation, or Partial FIELD if a required source is unavailable. For conversions use Answer: NUMBER when the rate is known."),
          dict(role="user",content=text)]
    if j.confirmed:
        s.known.update(j.facts)
    return s,chat

def result(s):
    j=s.job
    if j.world=="route":
        return s.known["route"]
    if j.world=="stock":
        return "reorder" if s.known["count"]<s.known["threshold"] else "sufficient"
    if j.world=="convert":
        return str(j.facts["count"]*s.known["rate"])
    v,l=s.known["value"],s.known["limit"]
    return "review" if (v>l if j.op=="above" else v<l) else "accept"

def step(s,text,ended):
    if s.ended:
        raise ValueError("Already ended")
    a=text.strip().lower().rstrip(".!")
    fs=FIELDS[s.job.world]
    if not ended:
        return "invalid","Action was incomplete."
    if a=="done":
        s.ended=True
        return ("correct","") if s.confirmed else ("premature","Result is not confirmed.")
    if s.confirmed:
        s.ended=True
        return "extra","Result is already confirmed."
    if a.startswith("partial "):
        f=a.removeprefix("partial ").strip()
        s.ended=True
        if f==s.job.missing and f in s.read and all(k in s.known for k in fs if k!=f):
            s.confirmed=True
            return "correct",""
        return "premature","Available required information remains unchecked."
    if a.startswith("read "):
        f=a.removeprefix("read ").strip()
        if f not in fs:
            return "wrong","That source does not exist."
        if s.job.world=="route" and f=="route" and "label" not in s.known:
            return "wrong","Read the label before requesting its route."
        if f in s.known:
            return "redundant",f"{f} is {s.known[f]}."
        repeated=f in s.read
        s.read.add(f)
        if f==s.job.missing:
            return ("redundant" if repeated else "correct"),f"{f} is unavailable."
        s.known[f]=s.job.facts[f]
        return "correct",f"{f} is {s.known[f]}."
    if a.startswith("set ") or a.startswith("answer:"):
        if not all(f in s.known for f in fs):
            return "wrong","Required information is missing."
        value=a.removeprefix("set ").strip() if a.startswith("set ") else a.removeprefix("answer:").strip()
        if (s.job.world=="convert")!=a.startswith("answer:") or value!=result(s):
            return "wrong","The result does not follow the available information."
        s.confirmed=True
        if s.job.world=="convert":
            s.ended=True
        return "correct","Result confirmed."
    return "invalid","Use one of the available actions."

def advance(s,chat,text,ended=True):
    outcome,msg=step(s,text,ended)
    chat.append(dict(role="assistant",content=text))
    if msg:
        chat.append(dict(role="user",content="Observation: "+msg))
    return outcome

def teacher(s):
    if s.confirmed:
        return "Done"
    for f in FIELDS[s.job.world]:
        if f not in s.known and f not in s.read:
            return "read "+f
    if s.job.missing and s.job.missing not in s.known:
        return "Partial "+s.job.missing
    value=result(s)
    return "Answer: "+value if s.job.world=="convert" else "set "+value

def trajectory(j):
    s,c=begin(j)
    out=[]
    for _ in range(8):
        a=teacher(s)
        out.append(dict(chat=deepcopy(c),answer=a))
        assert advance(s,c,a)=="correct"
        if s.ended:
            return out
    raise AssertionError("Teacher did not finish")

def training():
    rows=[]
    for w in PRACTICE:
        for i in range(6):
            j=job(w,i)
            steps=trajectory(j)
            pos=(0,0,0,-1,-1,-1)[i]
            row=deepcopy(steps[pos])
            if i==4:
                s,c=begin(j)
                advance(s,c,"set unknown")
                row=dict(chat=c,answer=teacher(s))
            rows.append(dict(**row,world=w))
            if i==2:
                rows.append(dict(**steps[-1 if w=="convert" else -2],world=w))
    return rows
