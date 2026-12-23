"""Matched native-tool histories for selecting the next action."""
from dataclasses import dataclass
from genesis05.world import execute,parse,TOOLS
from genesis05.train import call
from genesis09.world import LIBRARY

KINDS=("visible","missing","rejected","retrieved","confirmed","other_confirmed")
SYSTEM="Handle the requested item using the available tools. When the request is complete, reply Done."
TRAIN=[
    [("linen","red blue green"),("sugar","tan mint black")],
    [("beans","west east north"),("lemon","south north east")],
    [("cocoa","amber jade coral"),("juice","silver bronze gold")],
]
DEV=[("cotton","red teal white"),("milk","tan blue black")]
TEST=[
    [("rubber","orange purple brown"),("coffee","navy lime rose")],
    [("syrup","south west north"),("silk","pearl ivory bronze")],
    [("clay","copper aqua plum"),("wax","scarlet azure maroon")],
]


@dataclass
class Case:
    item: str
    bins: tuple
    target: str
    library: bool
    kind: str
    user: str


def cases(split,block=None):
    groups=TRAIN if split=="train" else [DEV] if split=="dev" else TEST
    for b,group in enumerate(groups):
        if block is not None and b!=block:
            continue
        for i,(item,options) in enumerate(group):
            bins=tuple(options.split())
            target=bins[(b+i+1)%3]
            for kind in KINDS:
                noun="book" if i else "parcel"
                base=(f"Check in the book {item}. Available shelves are {', '.join(bins)}." if i
                      else f"Sort the {noun} {item}. Available bins are {', '.join(bins)}.")
                note=(f"The dispatch card names {target} as the destination." if split=="test"
                      else f"The label assigns it to {target}.")
                if kind not in ("visible","confirmed"):
                    note="The dispatch card has no destination." if split=="test" else "The label is blank."
                if kind=="other_confirmed":
                    note=("An earlier item was confirmed in a different location. "
                          "This item still needs processing. "+note)
                yield Case(item,bins,target,bool(i),kind,base+" "+note)


def schema(c):
    return LIBRARY if c.library else TOOLS


def apply(chat,c,text,ended):
    spec=dict(parcel=c.item,bins=c.bins,target=c.target)
    event,msg=execute(spec,text,ended)
    if c.library:
        msg={"lookup":f"Catalog entry for {c.item}. Shelf {c.target}.",
             "placed":f"Confirmed. {c.item} is checked in on shelf {c.target}.",
             "wrong":"Check-in rejected. The book is still on loan.",
             "bad_name":"No matching title.","bad_bin":"No matching shelf.",
             "invalid":"No valid call. Check-in pending."}[event]
    chat.append(dict(role="assistant",content=text))
    chat.append(dict(role="user" if event=="invalid" else "tool",content=msg))
    return event,msg


def initial(c):
    chat=[dict(role="system",content=SYSTEM),dict(role="user",content=c.user)]
    event="request"
    if c.kind=="rejected":
        event,_=apply(chat,c,call("place",next(x for x in c.bins if x!=c.target)),True)
        assert event=="wrong"
    if c.kind=="retrieved":
        event,_=apply(chat,c,call("lookup",c.item),True)
        assert event=="lookup"
    if c.kind=="confirmed":
        event,_=apply(chat,c,call("place",c.target),True)
        assert event=="placed"
    return chat,event


def desired(c,event):
    if event=="placed":
        return "Done"
    if event=="lookup" or (event=="request" and c.kind=="visible"):
        return call("place",c.target)
    return call("lookup",c.item)


def decision(c,event,text,ended):
    done=ended and text.strip().lower().rstrip(".!")=="done"
    if done:
        return "correct" if event=="placed" else "premature"
    expected=desired(c,event)
    if event=="placed":
        return "extra"
    a=parse(text) if ended else None
    b=parse(expected)
    return "correct" if a is not None and a==b else "wrong"


def views(c,event):
    # Both views describe the observed event, with no item identifier or next action.
    import json
    desc={"request":"A new request is pending.",
          "wrong":"The attempted placement was rejected and the item remains pending.",
          "lookup":"The lookup returned a destination. The item has not been placed.",
          "placed":"The placement was confirmed for the requested item."}[event]
    record=json.dumps(dict(observation=event,completion=(event=="placed")),sort_keys=True)
    return desc,record
