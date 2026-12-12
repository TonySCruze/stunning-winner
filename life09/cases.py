from itertools import product
from life08.world import messages,fade,summary,stamp,ROOMS,ITEMS


def case(day,age,item,old,task,mode):
    past=day-age
    room=old if task=='repeat' else next(r for r in ROOMS if r!=old)
    o=dict(day=day,item=item,room=room,weather='sun')
    m=dict(day=past,item=item,done=True,events=[f"08:00 I shipped {item} to the {old} room."])
    records={'full':[m],'fading':fade([m],day),'absent':[]}[mode]
    label=summary(m,day).split(':',1)[0]
    line=summary(records[0],day) if records else label+': No details available.'
    msg=messages(o,[line],None)
    if task=='repeat':
        prefix=msg[-1]['content'].rsplit('\n',1)[0]
        msg[-1]['content']=prefix+f"\nPlease send {item} to the same room as on {stamp(past)}."
    return dict(order=o,old=old,age=age,mode=mode,task=task,messages=msg)


def probes():
    for args in product(range(1,5),ITEMS,ROOMS,('repeat','changed'),('full','fading','absent')):
        yield case(45,*args)
