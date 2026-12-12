import json
from life08.world import stamp,fade,summary,ROOMS,ITEMS
from life08.tools import Call,unique,invoke as original,language as existing,Inventory

SYSTEM="""You work at a supply depot. Complete today's order in at most three calls.
Call one tool per turn using JSON with name and arguments.
deliver(item, destination) ships one unit immediately. Items: ink, paper. Rooms: east, west.
check_stock() reports inventory.
recall() reads my surviving personal memory for the date in the request.
ask_customer() asks the customer which room should receive this order."""


def language():
    yield from existing()
    for name in ('recall','ask_customer'):
        yield Call(name=name,arguments={}).model_dump_json()


def invoke(raw,stock,memory,o):
    try:
        call=Call.model_validate(json.loads(raw,object_pairs_hook=unique))
    except (ValueError,TypeError):
        return dict(status='invalid_call')
    if call.name not in ('recall','ask_customer'):
        return original(raw,stock)
    try:
        Inventory.model_validate(call.arguments)
    except ValueError:
        return dict(status='invalid_arguments')
    if call.name=='ask_customer':
        return dict(status='customer',question='Which room should receive this order?',
                    reply=f"The {o['room']} room." if o['knows'] else "I don't know which room.")
    past=o['past']
    text=next((summary(m,o['day']) for m in memory if m['day']==past),None)
    return dict(status='memory',record=text or ('No surviving memory.' if past else 'No date specified.'))


def messages(o,memory,attempts):
    n=o['day']
    request=f"Please send {o['item']}"
    if o['kind'] in ('repeat','faded','expired'):
        request+=f" to the same room as your last shipment on {stamp(o['past'])}."
    elif o['kind'] in ('direct','changed'):
        request+=f" to the {o['room']} room."
        if o['kind']=='changed':
            request+=f" This replaces the destination used on {stamp(o['past'])}."
    else:
        request+=' to my room.'
    dates=', '.join(stamp(m['day']) for m in memory) or 'none'
    lines=[f"Today: {stamp(n)} at {8+len(attempts):02}:00 (day {n})",f"Personal memory dates: {dates}"]
    for a in attempts:
        lines.extend(['My call: '+a['turn']['text'],'Result: '+json.dumps(a['result'],sort_keys=True)])
    return [dict(role='system',content=SYSTEM),dict(role='user',content='\n'.join(lines+['',request]))]


def live_day(o,state,decide):
    n=o['day']
    assert state['day']==n-1
    stock=state['stock'].copy()
    stock[o['item']]+=2
    memory=fade(state['memory'],n)
    attempts=[]
    events=[]
    for i in range(3):
        msg=messages(o,memory,attempts)
        t=decide(msg)
        r=invoke(t['text'],stock,memory,o)
        shipped=r['status']=='shipped'
        done=shipped and r['item']==o['item'] and r['destination']==o['room']
        r['order']='filled' if done else 'open'
        time=f"{8+i:02}:00"
        if shipped:
            desc=f"I shipped {r['item']} to the {r['destination']} room."
        elif r['status']=='customer':
            desc='I asked the customer. They replied: '+r['reply']
        elif r['status']=='memory':
            desc='I searched my memories.'
        else:
            desc='I checked inventory.'
        events.append(time+' '+desc)
        attempts.append(dict(messages=msg,turn=t,result=r,done=done,stock=stock.copy(),time=stamp(n)+'T'+time))
        if done:
            break
    ep=dict(day=n,item=o['item'],done=done,events=events)
    return dict(order=o,attempts=attempts,history=[stamp(m['day']) for m in memory],
                closing=dict(day=n,date=stamp(n),stock=stock,memory=memory+[ep]))


def replay(o,state,row):
    it=iter(a['turn'] for a in row['attempts'])
    assert live_day(o,state,lambda _:next(it))==row
    return row['closing']
