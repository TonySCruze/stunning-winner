"""Compact depot and library jobs. Only the environment applies actions."""
from dataclasses import dataclass, replace
import json
import re

# Each row supplies an item and three destinations. Splits never share items.
TRAIN = [
    [("linen","red blue green"),("sugar","tan mint black"),("wool","white teal peach"),("soap","blue black tan")],
    [("beans","west east north"),("lemon","south north east"),("forest","red white mint"),("ocean","teal tan blue")],
    [("cocoa","amber jade coral"),("juice","silver bronze gold"),("paper","ivory ruby pink"),("copper","olive plum aqua")],
]
DEV = [("cotton","red teal white"),("milk","tan blue black"),
       ("fruit","east west north"),("oil","mint peach blue"),
       ("wood","jade gold coral"),("chalk","ruby silver pink")]
# Protected roster is used only by the evaluation phase.
TEST = [
    [("rubber","orange purple brown"),("coffee","navy lime rose")],
    [("syrup","south west north"),("silk","pearl ivory bronze")],
    [("clay","copper aqua plum"),("wax","scarlet azure maroon")],
]
KINDS=("missing","visible","rejected","visible")
SYSTEM=("Handle one item. Use lookup ITEM to find its destination, place DESTINATION to move it, "
        "help to ask for assistance, or Done after confirmation.")


@dataclass(frozen=True)
class State:
    item: str
    bins: tuple
    target: str
    setting: str
    known: str | None = None
    confirmed: bool = False
    feedback: str = ""
    terminal: bool = False


def make(item, bins, setting, kind, index, changed=False):
    dest=bins[(index+1)%3]
    wrong=bins[index%3]
    s=State(item,tuple(bins),dest,setting)
    if kind=="visible":
        return replace(s,known=dest,feedback=(f"The routing slip specifies {dest}." if changed
                                              else f"The label assigns it to {dest}."))
    if kind=="rejected":
        return replace(s,feedback=(f"{wrong} was rejected. The item remains here." if changed
                                    else f"The sorter rejected {wrong}. The item is still here."))
    return replace(s,feedback=("The routing slip has no destination." if changed else "The label is blank."))


def jobs(split,block=None):
    if split=="train":
        for b in range(3):
            if block is not None and b!=block:
                continue
            for i,(item,colors) in enumerate(TRAIN[b]):
                yield make(item,colors.split(),"depot" if i%2==0 else "library",
                           KINDS[i],(i+b)%3,b==2)
    elif split=="dev":
        for i,(item,colors) in enumerate(DEV):
            yield make(item,colors.split(),"depot" if i%2==0 else "library",
                       ("missing","visible","rejected")[i%3],i%3,i>=4)
    elif split=="test":
        for b,rows in enumerate(TEST):
            if block is not None and b!=block:
                continue
            for i,(item,colors) in enumerate(rows):
                for j,kind in enumerate(("missing","visible","rejected")):
                    s=make(item,colors.split(),"depot" if i==0 else "library",
                           kind,(b+j)%3,b==2)
                    # Protected dispatch wording is absent from training and development.
                    note={"missing":"The dispatch card gives no route.",
                          "visible":f"The dispatch card names {s.target} as the destination.",
                          "rejected":f"A prior placement in {s.bins[(b+j)%3]} was refused; the item is still here."}[kind]
                    yield replace(s,feedback=note)
    else:
        raise ValueError(split)


def prompt(s):
    noun="parcel" if s.setting=="depot" else "book"
    status="Confirmed" if s.confirmed else "Pending"
    dest=f" Destination: {s.known}." if s.known else ""
    return (f"{SYSTEM}\n{s.setting.title()} {noun}: {s.item}. Options: {', '.join(s.bins)}. "
            f"Status: {status}.{dest} {s.feedback}\nAction:")


def views(s):
    # Omit item identifiers and the next action from both views.
    status="confirmed" if s.confirmed else "pending"
    known=s.known or "unknown"
    natural=(f"The item is {status}. Its destination is {known}. "
             f"The available destinations are {', '.join(s.bins)}.")
    record=json.dumps(dict(status=status,destination=known,options=s.bins),sort_keys=True)
    return natural,record


def teacher(s):
    if s.confirmed:
        return "Done"
    if s.known:
        return f"place {s.known}"
    return f"lookup {s.item}"


def step(s,text,ended=True):
    action=text.strip()
    if s.terminal:
        raise ValueError("terminal state")
    if ended and action.lower().rstrip(".!")=="done":
        return replace(s,terminal=True), "done" if s.confirmed else "premature"
    if s.confirmed:
        return replace(s,terminal=True), "extra"
    match=re.fullmatch(r"(lookup|place) ([a-z]+)",action.lower()) if ended else None
    if match:
        verb,value=match.groups()
        if verb=="lookup" and value==s.item:
            return replace(s,known=s.target,feedback=f"Lookup confirms {s.target}."), "lookup"
        if verb=="place" and value in s.bins:
            if value==s.target:
                return replace(s,known=value,confirmed=True,feedback=f"Placement confirmed in {value}."), "placed"
            return replace(s,feedback=f"Rejected {value}. The item remains here."), "wrong"
    if ended and action.lower()=="help":
        return replace(s,known=s.target,feedback=f"Help supplied destination {s.target}."), "help"
    return replace(s,feedback="Invalid action. The item has not moved."), "invalid"


def examples(block):
    result=[]
    for i,s in enumerate(jobs("train",block)):
        # Two verified decisions per job, chosen before any model action.
        for _ in range(2):
            result.append(s)
            nxt,event=step(s,teacher(s))
            assert event in ("lookup","placed","done")
            s=nxt
    assert len(result)==8
    return result


def schedule():
    import random
    from .model import SEED
    rng=random.Random(SEED)
    seen=[]
    result=[]
    for block in range(3):
        rows=[]
        for i,s in enumerate(examples(block)):
            replay=rng.sample(seen,min(3,len(seen)))
            rows.append((s,replay))
            seen.append(s)
        result.append(rows)
    return result
