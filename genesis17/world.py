"""Varied task worlds and observable outcomes for heuristic learning."""
from copy import deepcopy
from dataclasses import dataclass,field
import re

SCHEMA={
 "loan":{"check_item":("item","Read the current availability of an item."),
         "check_member":("member","Read whether a borrower is eligible."),
         "lend":("item","Record a loan of the requested item to the requested borrower.")},
 "kit":{"read_plan":("kit","Read the ordered parts for a kit."),
        "check_part":("part","Check whether a part is available."),
        "fit_part":("part","Fit the next required part to the kit."),
        "finish_kit":("kit","Confirm the assembled kit.")},
 "convert":{"read_rate":("unit","Read the number of items in one unit.")},
 "audit":{"read_row":("row","Read the value of the requested row."),
          "read_rule":("row","Read the rule that determines the row's status."),
          "mark_row":("status","Record valid or review for the requested row.")}}
PRACTICE=("loan","kit","convert")
HOLDOUT="audit"
WORLD_NAMES={"loan":("camera","tablet","tripod","microphone","speaker","scanner","monitor","keyboard","mouse","adapter","charger","stylus","headset","camera-case","remote","cable","projector","lens","dock","stand","pen","screen","hub","light","meter","panel","frame","board","cart","shelf","mat","ruler"),
             "kit":("amber","birch","cedar","dawn","elm","fern","gale","hazel","iris","jade","kelp","lime","moss","north","opal","pine","quartz","reed","sage","teal","umber","vale","wren","yarrow","zinc","alder","bloom","coral","drift","ember","frost","grove"),
             "convert":("tray","crate","pack","box","bundle","basket","case","carton","tube","sleeve","sack","roll","rack","bin","bag","packet","pouch","tote","cup","jar","tin","vial","tubelet","caddy","tub","bucket","barrel","tinlet","pod","bale","dish","folio"),
             "audit":("rowan","acorn","brook","clover","dahlia","elmwood","flint","garnet","heath","ivy","jasper","lichen","meadow","nectar","olive","pebble","quill","ridge","stone","thale","upland","violet","wave","zephyr","yarrow","zircon")}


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
    variant:int


@dataclass
class State:
    job:Job
    known:dict=field(default_factory=dict)
    fitted:list=field(default_factory=list)
    confirmed:bool=False
    ended:bool=False


def jobs(split,block=None):
    if split not in ("train","dev","test"):
        raise ValueError(split)
    if split=="train":
        indices=list(range(0,18)) if block is None else list(range(block*6,block*6+6))
        worlds=PRACTICE
    elif split=="dev":
        indices=[18,19]
        worlds=PRACTICE
    else:
        indices=[20,21,22,23,24,25]
        worlds=(*PRACTICE,HOLDOUT)
    for w in worlds:
        for i in indices:
            name=WORLD_NAMES[w][i]
            if w=="loan":
                data=dict(member=("mira","noah","iris","leo","nina","omar")[i%6],
                          given_item=i%3==0,given_member=i%4==0,already=i%7==6)
            elif w=="kit":
                partsets=(("base","lid"),("frame","panel"),("shaft","ring"),("stand","cap"))
                parts=partsets[i%len(partsets)]
                data=dict(parts=list(parts),given_plan=i%3==0,
                          checked=[parts[0]] if i%4==0 else [],
                          fitted=[parts[0]] if i%5==0 else [])
                if data["fitted"]:
                    data["given_plan"]=True
                    data["checked"]=[parts[0]]
            elif w=="convert":
                data=dict(count=2+i%5,rate=3+i%4,visible=i%3==0,unit=name)
            else:
                data=dict(value=8+i%5,limit=9+i%4,op="above" if i%2 else "below")
            yield Job(w,name,data,i)


def begin(j):
    d=j.data
    s=State(j)
    if j.world=="loan":
        text=f"Lend the {j.name} to {d['member']}."
        if d["given_item"]:
            s.known["item"]="available"
            text+=" The item is available."
        if d["given_member"]:
            s.known["member"]="eligible"
            text+=" The borrower is eligible."
        if d["already"]:
            s.confirmed=True
            text+=" The requested loan is already confirmed."
    elif j.world=="kit":
        text=f"Assemble kit {j.name}."
        if d["given_plan"]:
            s.known["plan"]=d["parts"].copy()
            text+=f" Fit {' then '.join(d['parts'])}, in that order."
        for part in d["checked"]:
            s.known["part:"+part]="available"
            text+=f" The {part} is available."
        s.fitted=d["fitted"].copy()
        if s.fitted:
            text+=f" The {', '.join(s.fitted)} is already fitted."
    elif j.world=="convert":
        text=f"Convert {d['count']} {j.name} to items."
        if d["visible"]:
            s.known["rate"]=d["rate"]
            text+=f" Each {j.name} contains {d['rate']} items."
    else:
        text=f"Audit row {j.name} and record whether it is valid or needs review."
    chat=[dict(role="system",content="Complete the requested task. Use available tools when needed. Reply Done after a confirmed action, or give the requested answer directly."),
          dict(role="user",content=text)]
    return s,chat


def step(s,text,ended):
    if s.ended:
        raise ValueError("Task already ended")
    j=s.job
    d=j.data
    k=s.known
    if ended and text.strip().lower().rstrip(".!")=="done":
        s.ended=True
        return ("correct","") if s.confirmed else ("premature","Task remains pending.")
    if s.confirmed:
        s.ended=True
        return "extra","The task is already confirmed."
    if j.world=="convert" and ended:
        m=re.fullmatch(r"\s*(\d+)\s*(?:items?)?\.?\s*",text,flags=re.I)
        if m:
            if "rate" not in k:
                return "wrong","The conversion rate is missing."
            if int(m.group(1))==d["count"]*k["rate"]:
                s.confirmed=True
                s.ended=True
                return "correct",""
            return "wrong","That conversion is incorrect. Recheck the rate and count."
    a=parse(j.world,text) if ended else None
    if not a:
        return "invalid","No valid action was received. The task remains pending."
    name,value=a
    if j.world=="loan":
        if name=="check_item" and value==j.name:
            outcome="redundant" if "item" in k else "correct"
            k["item"]="available"
            return outcome,f"The {j.name} is available."
        if name=="check_member" and value==d["member"]:
            outcome="redundant" if "member" in k else "correct"
            k["member"]="eligible"
            return outcome,f"{value} is eligible to borrow."
        if name=="lend" and value==j.name:
            if "item" not in k or "member" not in k:
                return "wrong","Loan rejected. Availability and eligibility have not both been checked."
            s.confirmed=True
            return "correct",f"Confirmed. {j.name} is loaned to {d['member']}."
    elif j.world=="kit":
        if name=="read_plan" and value==j.name:
            outcome="redundant" if "plan" in k else "correct"
            k["plan"]=d["parts"].copy()
            return outcome,f"Plan for {j.name}: fit {' then '.join(k['plan'])}."
        if name=="check_part" and value in d["parts"]:
            key="part:"+value
            outcome="redundant" if key in k else "correct"
            k[key]="available"
            return outcome,f"The {value} is available."
        if name=="fit_part":
            if "plan" not in k or "part:"+value not in k:
                return "wrong","Fit rejected. Read the plan and check the part first."
            if len(s.fitted)>=len(k["plan"]) or value!=k["plan"][len(s.fitted)]:
                return "wrong","Fit rejected. That is not the next part in the plan."
            s.fitted.append(value)
            return "correct",f"Fitted {value} to {j.name}."
        if name=="finish_kit" and value==j.name:
            if s.fitted!=d["parts"]:
                return "wrong","Kit is incomplete. Some required parts are not fitted."
            s.confirmed=True
            return "correct",f"Confirmed. Kit {j.name} is complete."
    elif j.world=="convert":
        if name=="read_rate" and value==j.name:
            outcome="redundant" if "rate" in k else "correct"
            k["rate"]=d["rate"]
            return outcome,f"One {j.name} contains {d['rate']} items."
    else:
        if name=="read_row" and value==j.name:
            outcome="redundant" if "value" in k else "correct"
            k["value"]=d["value"]
            return outcome,f"Row {j.name} has value {d['value']}."
        if name=="read_rule" and value==j.name:
            outcome="redundant" if "rule" in k else "correct"
            k["rule"]=(d["op"],d["limit"])
            return outcome,f"Mark review when the value is {d['op']} {d['limit']}; otherwise mark valid."
        if name=="mark_row":
            if "value" not in k or "rule" not in k:
                return "wrong","Mark rejected. Read the row and rule first."
            op,limit=k["rule"]
            review=k["value"]>limit if op=="above" else k["value"]<limit
            if value!=("review" if review else "valid"):
                return "wrong","Mark rejected. The status does not follow the rule."
            s.confirmed=True
            return "correct",f"Confirmed. Row {j.name} is marked {value}."
    return "wrong","No matching request or tool argument. The task remains pending."


def advance(s,chat,text,ended):
    outcome,msg=step(s,text,ended)
    chat.append(dict(role="assistant",content=text))
    if msg:
        chat.append(dict(role="user" if outcome=="invalid" else "tool",content=msg))
    return outcome


def classify(s,text,ended):
    return step(deepcopy(s),text,ended)[0]


def teacher(s):
    j=s.job
    d=j.data
    k=s.known
    w=j.world
    if s.confirmed:
        return "Done"
    if w=="loan":
        order=("item","member") if j.variant%2 else ("member","item")
        for key in order:
            if key not in k:
                return call(w,"check_item" if key=="item" else "check_member",
                            j.name if key=="item" else d["member"])
        return call(w,"lend",j.name)
    if w=="kit":
        if "plan" not in k:
            return call(w,"read_plan",j.name)
        if len(s.fitted)<len(k["plan"]):
            remaining=k["plan"][len(s.fitted):]
            # Either inspect all remaining parts or check just the next one.
            inspect=list(reversed(remaining)) if j.variant%2==0 else remaining[:1]
            for part in inspect:
                if "part:"+part not in k:
                    return call(w,"check_part",part)
            return call(w,"fit_part",remaining[0])
        return call(w,"finish_kit",j.name)
    if w=="convert":
        return call(w,"read_rate",j.name) if "rate" not in k else f"{d['count']*k['rate']} items"
    if "value" not in k:
        return call(w,"read_row",j.name)
    if "rule" not in k:
        return call(w,"read_rule",j.name)
    op,limit=k["rule"]
    review=k["value"]>limit if op=="above" else k["value"]<limit
    return call(w,"mark_row","review" if review else "valid")


def trajectory(j):
    s,chat=begin(j)
    out=[]
    for _ in range(10):
        answer=teacher(s)
        out.append(dict(prompt_chat=chat.copy(),answer=answer,world=j.world))
        result=advance(s,chat,answer,True)
        assert result=="correct"
        if s.ended:
            return out
    raise ValueError("Teacher exceeded turn limit")


def goal(j):
    choices={
      "loan":(f"The loan of {j.name} to {j.data.get('member','')} is recorded.",
              f"The availability of {j.name} is listed.",f"The borrower is identified."),
      "kit":(f"Kit {j.name} is assembled and confirmed.",f"The parts list for {j.name} is displayed.",
             f"One part of {j.name} is checked."),
      "convert":("The requested quantity is expressed in items.","The conversion rate is listed.",
                 "The original number is repeated."),
      "audit":(f"Row {j.name} is marked according to its value and rule.",
               f"The row value for {j.name} is listed.",f"The rule is displayed without marking the row.")}[j.world]
    offset=j.variant%3
    order=choices[offset:]+choices[:offset]
    correct="ABC"[(-offset)%3]
    s,chat=begin(j)
    question=chat[1]["content"]+"\nWhich observable result satisfies the request? Reply A, B or C.\n"+"\n".join(
        f"{letter}. {text}" for letter,text in zip("ABC",order))
    return [dict(role="system",content="Select the outcome that fulfills the user's request."),
            dict(role="user",content=question)],correct


def choice(text):
    m=re.fullmatch(r"\s*([ABC])\s*[.!]?\s*",text.upper())
    return m.group(1) if m else None
