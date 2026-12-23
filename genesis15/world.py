"""Receiving jobs with explicit tool errors and observable recovery feedback."""
from dataclasses import replace
from genesis14.world import make,begin as initial,apply as native_apply,teacher,classify,call,parse,TOOLS,TYPES

SCENARIOS=("bad_inspect","bad_inspect_twice","bad_guide","bad_place","missing_place",
           "bad_inspect_guided","bad_guide_inspected","bad_bin","clean","confirmed")
ROSTERS={
    "train":[(["helmet","mug","notebook","crate"],["copper","jade","ivory"]),
             (["bell","jar","pouch","plate"],["scarlet","aqua","bronze"]),
             (["clock","bucket","spoon","radio"],["ochre","indigo","sienna"])],
    "dev":[(["violin","thimble","spool","goblet"],["amber","pearl","plum"])],
    "test":[(["apron","compass","saucer","trumpet"],["orange","purple","brown"]),
            (["mitten","lantern","casket","trophy"],["navy","lime","rose"]),
            (["fiddle","statuette","tassel","brooch"],["silver","teal","pink"])]
}


def jobs(split,block=None):
    for b,(items,bins) in enumerate(ROSTERS[split]):
        if block is not None and b!=block:
            continue
        for i,scenario in enumerate(SCENARIOS):
            yield make(items[i%len(items)],bins,b,i,scenario,split=="test")


def apply(s,chat,text,ended):
    action=parse(text) if ended else None
    message=None
    if action and not s.placed and not s.ended:
        name,value=action
        if name=="inspect" and value!=s.job.item:
            message="Inspection failed. No parcel matched the supplied name. The request remains pending."
        elif name=="guide" and value!="routing":
            message="No guide was returned for that topic. The routing request remains pending."
        elif name=="place" and value not in s.job.bins:
            message="Unknown bin. The parcel remains here."
    if message is not None:
        chat.append(dict(role="assistant",content=text))
        chat.append(dict(role="tool",content=message))
        return s,"rejected"
    return native_apply(s,chat,text,ended)


def begin(job):
    sc=job.scenario
    bases={"bad_inspect":"no_type","bad_inspect_twice":"neither","bad_guide":"no_rule",
           "bad_place":"both","missing_place":"neither","bad_inspect_guided":"guided",
           "bad_guide_inspected":"inspected","bad_bin":"both","clean":"neither","confirmed":"confirmed"}
    if sc not in bases:
        raise ValueError(sc)
    s,chat=initial(replace(job,scenario=bases[sc]))
    s=replace(s,job=job)
    wrong=next(x for x in job.bins if x!=job.rule[TYPES.index(job.typ)])
    actions={
        "bad_inspect":[call("inspect","shipment")],
        "bad_inspect_twice":[call("inspect","shipment"),call("inspect","parcel")],
        "bad_guide":[call("guide","destination")],
        "bad_place":[call("place",wrong)],
        "missing_place":[call("place",job.bins[0])],
        "bad_inspect_guided":[call("inspect","shipment")],
        "bad_guide_inspected":[call("guide","destination")],
        "bad_bin":[call("place","unknown")],
    }
    for action in actions.get(sc,()):
        s,event=apply(s,chat,action,True)
        assert event in ("rejected","wrong","missing")
    return s,chat
