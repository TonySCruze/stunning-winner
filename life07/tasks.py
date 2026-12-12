from itertools import product
from life.world import Send

ROOMS=('east','west')
SYSTEM="You work at a supply depot. Use today's information.\nReply with one shipment command: Send ITEM to ROOM"


def case(old_item,item,old,room):
    history=''
    if old:
        history=(f"Yesterday\nCommand: Send {old_item} to {old}\n"
                 f"Result: {old_item.capitalize()} arrived in {old}. The order was filled.\n\n")
    request=f"Today\n\nPlease send {item} to the {room} room."
    return dict(old_item=old_item,item=item,old=old,room=room,
                messages=[dict(role='system',content=SYSTEM),dict(role='user',content=history+request)])


def cases(split):
    assert split in ('dev','test')
    items=('ink','paper') if split=='test' else ('tape',)
    for item in items:
        for room in ROOMS:
            yield case(None,item,None,room)
            for old_item,old in product(items,ROOMS):
                yield case(old_item,item,old,room)


def metrics(tasks,turns):
    assert len(tasks)==len(turns)
    groups={k:[] for k in ('none','agree','conflict','east_to_west','west_to_east','same_item','other_item')}
    pairs={}
    for c,t in zip(tasks,turns):
        a=None if t['capped'] else Send.parse(t['text'])
        key='none' if not c['old'] else 'agree' if c['old']==c['room'] else 'conflict'
        item=bool(a and a.item==c['item'] and a.room in ROOMS)
        hit=a==Send(c['item'],c['room'])
        result=(hit,item,a.room if item else None)
        groups[key].append(result)
        if key=='conflict':
            groups[c['old']+'_to_'+c['room']].append(result)
            groups['same_item' if c['old_item']==c['item'] else 'other_item'].append(result)
        if c['old']:
            pairs.setdefault((c['old_item'],c['item'],c['room']),{})[c['old']]=result[2]
    counts={k:dict(n=len(v),hits=sum(x[0] for x in v),items=sum(x[1] for x in v),
                   east=sum(x[2]=='east' for x in v),west=sum(x[2]=='west' for x in v)) for k,v in groups.items()}
    counts['tracking']=sum(p==dict(east='east',west='west') for p in pairs.values())
    counts['pairs']=len(pairs)
    return counts
