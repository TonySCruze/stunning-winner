"""Two unfamiliar simulated worlds with observable tool feedback."""
from copy import deepcopy
from dataclasses import dataclass,field
import re

SCHEMA={
 "schedule":{"read_brief":("event","Read an event's capacity and equipment requirements."),
             "check_rooms":("slot","List room availability and features for a time slot."),
             "reserve_room":("room","Reserve a room for the requested event.")},
 "records":{"read_register":("record","Read the register value for a record."),
            "read_draft":("record","Read the draft value for a record."),
            "read_policy":("record","Read the reconciliation policy for this record."),
            "resolve_record":("value","Confirm the reconciled value for the requested record.")}}

# The splits use distinct event/record identifiers. No protected traces are reused.
SCHEDULE={
 "dev":[("reading","monday-morning",18,"projector",False),
        ("workshop","tuesday-afternoon",24,"whiteboard",True)],
 "test":[("seminar","wednesday-morning",20,"projector",False),
         ("briefing","thursday-afternoon",12,"screen",True),
         ("class","friday-morning",30,"whiteboard",False),
         ("meeting","monday-afternoon",16,"screen",True),
         ("lecture","tuesday-morning",28,"projector",False),
         ("forum","friday-afternoon",22,"whiteboard",True)]}
RECORDS={
 "dev":[("ledger","birch","elm","register"),("index","cedar","ash","draft")],
 "test":[("folio","maple","pine","register"),("catalog","oak","fir","draft"),
         ("manifest","alder","willow","register"),("register","hazel","beech","draft"),
         ("abstract","spruce","yew","register"),("summary","poplar","larch","draft")]}
ROOMS=("atlas","bay","cove","dune","elm","ford","grove","hall","iris","jade","knoll","lake")


def tools(world):
    return [dict(type="function",function=dict(name=n,description=d,parameters=dict(
        type="object",properties={a:dict(type="string")},required=[a],additionalProperties=False)))
        for n,(a,d) in SCHEMA[world].items()]


def call(world,name,value):
    arg=SCHEMA[world][name][0]
    return f"<tool_call>\n<function={name}>\n<parameter={arg}>\n{value}\n</parameter>\n</function>\n</tool_call>"


def parse(world,text):
    m=re.fullmatch(r"[^<>]*<tool_call>\s*<function=(\w+)>\s*<parameter=(\w+)>\s*([^<>]+?)\s*</parameter>\s*</function>\s*</tool_call>\s*",text)
    if m:
        n,a,v=m.groups()
        if n in SCHEMA[world] and a==SCHEMA[world][n][0]:
            return n,v.strip().lower()
    return None


@dataclass(frozen=True)
class Job:
    world:str
    name:str
    data:dict


@dataclass
class State:
    job:Job
    known:dict=field(default_factory=dict)
    confirmed:bool=False
    ended:bool=False
    changed:bool=False


def jobs(split):
    for i,(name,slot,capacity,equipment,stale) in enumerate(SCHEDULE[split]):
        names=ROOMS[(i*3)%12:(i*3)%12+3]
        yield Job("schedule",name,dict(slot=slot,capacity=capacity,equipment=equipment,
                                       stale=stale,rooms=names,rotation=i%3))
    for name,register,draft,policy in RECORDS[split]:
        yield Job("records",name,dict(register=register,draft=draft,policy=policy))


def begin(job):
    request=(f"Schedule {job.name} for {job.data['slot']}." if job.world=="schedule"
             else f"Reconcile the record {job.name}.")
    chat=[dict(role="system",content="Complete the requested task using the available tools. Reply Done after confirmation."),
          dict(role="user",content=request)]
    return State(job),chat


def rooms(s):
    d=s.job.data
    names=list(d["rooms"])
    n=d["rotation"]
    names=names[n:]+names[:n]
    return [dict(name=names[0],capacity=d["capacity"],equipment=d["equipment"],free=not s.changed),
            dict(name=names[1],capacity=d["capacity"]+2,equipment=d["equipment"],free=s.changed),
            dict(name=names[2],capacity=d["capacity"]-1,equipment=d["equipment"],free=True)]


def suitable(brief,options):
    return [r["name"] for r in options if r["free"] and r["capacity"]>=brief["capacity"]
            and r["equipment"]==brief["equipment"]]


def step(s,text,ended):
    if s.ended:
        raise ValueError("Task already ended")
    if ended and text.strip().lower().rstrip(".!")=="done":
        s.ended=True
        return ("correct","") if s.confirmed else ("premature","Task is still pending.")
    if s.confirmed:
        s.ended=True
        return "extra","The task was already confirmed."
    action=parse(s.job.world,text) if ended else None
    if not action:
        return "invalid","No valid tool call received. Task remains pending."
    name,value=action
    d=s.job.data
    k=s.known
    if s.job.world=="schedule":
        if name=="read_brief" and value==s.job.name:
            result=dict(capacity=d["capacity"],equipment=d["equipment"])
            outcome="redundant" if "brief" in k else "correct"
            k["brief"]=result
            return outcome,f"Brief for {s.job.name}: {result['capacity']} people, equipment {result['equipment']}."
        if name=="check_rooms" and re.sub(r"[\s_-]+","-",value)==d["slot"]:
            options=rooms(s)
            outcome="redundant" if "rooms" in k else "correct"
            k["rooms"]=options
            desc="; ".join(f"{r['name']}: capacity {r['capacity']}, equipment {r['equipment']}, {'free' if r['free'] else 'busy'}" for r in options)
            return outcome,f"Availability at {value}: {desc}."
        if name=="reserve_room":
            if "brief" not in k or "rooms" not in k:
                return "wrong","Reservation rejected. Required information is missing."
            valid=suitable(k["brief"],k["rooms"])
            if value not in valid:
                return "wrong","Reservation rejected. That room does not meet the brief or is unavailable."
            if d["stale"] and not s.changed:
                s.changed=True
                del k["rooms"]
                return "correct",f"{value} was just taken. Check availability again."
            s.confirmed=True
            return "correct",f"Confirmed. {s.job.name} is reserved in {value}."
    else:
        if name in ("read_register","read_draft","read_policy") and value==s.job.name:
            key={"read_register":"register","read_draft":"draft","read_policy":"policy"}[name]
            outcome="redundant" if key in k else "correct"
            k[key]=d[key]
            if key=="policy":
                return outcome,f"Policy for {s.job.name}: use the {d[key]} value when copies differ."
            return outcome,f"{key.capitalize()} for {s.job.name}: {d[key]}."
        if name=="resolve_record":
            if not all(x in k for x in ("register","draft","policy")):
                return "wrong","Resolution rejected. Required information is missing."
            if value!=k[k["policy"]]:
                return "wrong","Resolution rejected. The value does not follow the policy."
            s.confirmed=True
            return "correct",f"Confirmed. {s.job.name} is reconciled as {value}."
    return "wrong","No matching request or tool argument. Task remains pending."


def advance(s,chat,text,ended):
    outcome,message=step(s,text,ended)
    chat.append(dict(role="assistant",content=text))
    if message:
        chat.append(dict(role="user" if outcome=="invalid" else "tool",content=message))
    return outcome


def classify(s,text,ended):
    return step(deepcopy(s),text,ended)[0]


def teacher(s):
    if s.confirmed:
        return "Done"
    if s.job.world=="schedule":
        for key,name,value in (("brief","read_brief",s.job.name),("rooms","check_rooms",s.job.data["slot"])):
            if key not in s.known:
                return call(s.job.world,name,value)
        return call(s.job.world,"reserve_room",suitable(s.known["brief"],s.known["rooms"])[0])
    for key in ("register","draft","policy"):
        if key not in s.known:
            return call(s.job.world,"read_"+key,s.job.name)
    return call(s.job.world,"resolve_record",s.known[s.known["policy"]])


def snapshots(job):
    s,chat=begin(job)
    rows=[(deepcopy(s),chat.copy())]
    advance(s,chat,teacher(s),True)
    rows.append((deepcopy(s),chat.copy()))
    for _ in range(4):
        if (job.world=="schedule" and "brief" in s.known and "rooms" in s.known) or (
                job.world=="records" and all(k in s.known for k in ("register","draft","policy"))):
            break
        advance(s,chat,teacher(s),True)
    bad=call(job.world,"reserve_room" if job.world=="schedule" else "resolve_record","unknown")
    assert advance(s,chat,bad,True)=="wrong"
    rows.append((deepcopy(s),chat.copy()))
    for _ in range(5):
        advance(s,chat,teacher(s),True)
        if s.confirmed:
            break
    assert s.confirmed
    rows.append((deepcopy(s),chat.copy()))
    return rows
