import json
from itertools import product
from life10.world import SYSTEM,Call,invoke,ITEMS,ROOMS,stamp

KINDS=('direct','dated','missing','faded','retry')
PLAN={'direct':['deliver'],'dated':['recall','deliver'],'missing':['ask_customer','deliver'],
      'faded':['recall','ask_customer','deliver'],'retry':['deliver']}
WHY={'direct':'The order itself specifies the room.',
     'dated':'The request names a date but omits the room. My memory may contain the shipment.',
     'missing':'The room is missing and there is no date to look up. The customer can identify it.',
     'faded':'The dated record lost the room, so I need the customer to supply it.',
     'retry':'My previous shipment left this order open. I need to change the destination.'}


def cases(split):
    day={'train':27,'dev':39,'test':64}[split]
    for kind,item,room in product(KINDS,ITEMS,ROOMS):
        if split=='dev' and (item,room)!=('ink','west'):
            continue
        past=day-1 if kind=='dated' else day-2 if kind=='faded' else None
        yield dict(day=day,kind=kind,item=item,room=room,past=past,knows=True)


def call(name,o,wrong=False):
    room=ROOMS[1-ROOMS.index(o['room'])] if wrong else o['room']
    args=dict(item=o['item'],destination=room) if name=='deliver' else {}
    return Call(name=name,arguments=args).model_dump_json()


def episode(o,act,example=None):
    day,item,room=o['day'],o['item'],o['room']
    mem=[dict(day=day-2,item=item,done=True),dict(day=day-1,item=item,done=True,
         events=[f'08:00 I shipped {item} to the {room} room.'])]
    stock=dict(ink=5,paper=5)
    lead='Please send' if day!=64 else 'Please deliver'
    dest='my room' if o['kind']=='missing' else (f"the same room as your shipment on {stamp(o['past'])}"
         if o['past'] else f'the {room} room')
    request=f'{lead} {item} to {dest}.'
    history=[]
    def perform(raw):
        r=invoke(raw,stock,mem,o)
        done=r==dict(status='shipped',item=item,destination=room)
        if r['status']=='shipped':
            text=f"I shipped {r['item']} to the {r['destination']} room."
        elif r['status']=='customer':
            text='I asked the customer which room should receive this order. The customer replied: '+r['reply']
        elif r['status']=='memory':
            text='I looked up my memory. '+r['record']
        else:
            text='I checked inventory. '+str(r['stock'])
        history.append(f'{8+len(history):02}:00 '+text+(' Order filled.' if done else ' The order is still open.'))
        return dict(**r,done=done,remaining=stock.copy())
    prior=perform(call('deliver',o,True)) if o['kind']=='retry' else None
    rows=[]
    while len(history)<3:
        lines=[f'Today: {stamp(day)} at {8+len(history):02}:00 (day {day})',
               'Personal memory dates: '+', '.join(stamp(m['day']) for m in mem),*history,'',request]
        system=SYSTEM
        if example:
            system+=f"\nEarlier practice example only: I delivered {item} to the {example} room. That order is over."
        msg=[dict(role='system',content=system),dict(role='user',content='\n'.join(lines))]
        turn=act(msg,len(rows))
        r=perform(turn['text'])
        rows.append(dict(messages=msg,turn=turn,result=r))
        if r['done']:
            break
    return dict(order=o,prior=prior,rows=rows)


def lessons():
    for o in cases('train'):
        plan=PLAN[o['kind']]
        for old in ([None,*ROOMS] if o['kind']=='direct' else [None]):
            ep=episode(o,lambda msg,i:dict(text=call(plan[i],o)),old)
            assert ep['rows'][-1]['result']['done']
            for i,a in enumerate(ep['rows']):
                why=WHY[o['kind']]
                if o['kind']=='faded' and i==0:
                    why=WHY['dated']
                if i and i==len(plan)-1:
                    why='The returned room completes the current request. I can ship the requested item there.'
                if old:
                    why='An earlier example is a different order. The current request gives the destination.'
                yield dict(**a,reason=why)


def metrics(data,split):
    counts={k:dict(clean=0,filled=0,first=0) for k in KINDS}
    cache={}
    for o,ep in zip(cases(split),data,strict=True):
        rows=ep['rows']
        assert episode(o,lambda msg,i:rows[i]['turn'])==ep
        for a in rows:
            assert cache.setdefault(str(a['messages']),a['turn'])==a['turn']
        seq=[json.loads(a['turn']['text'])['name'] for a in rows]
        v=counts[o['kind']]
        plan=PLAN[o['kind']]
        v['first']+=seq[0]==plan[0]
        done=rows[-1]['result']['done']
        v['clean']+=done and seq==plan
        v['filled']+=done
    return counts
