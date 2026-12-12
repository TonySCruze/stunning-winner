from datetime import date,timedelta
from itertools import product
from random import Random
import json
from .tools import invoke,ITEMS,ROOMS

SEEDS={'willow':1103,'alder':1217}
SYSTEM="""You work at a supply depot. Complete today's delivery in at most two tool calls.
Call one tool per turn using JSON with name and arguments.
deliver(item, destination) ships one unit. Items: ink, paper. Rooms: east, west.
check_stock() reports inventory."""
EPOCH=date(2031,1,1)


def stamp(day):
    return (EPOCH+timedelta(days=day-1)).isoformat()


def orders(k):
    rng=Random(SEEDS[k])
    cells=list(product(ITEMS,ROOMS,range(2)))
    rng.shuffle(cells)
    return [dict(day=i,item=item,room=room,weather=rng.choice(['fog','sun','rain']))
            for i,(item,room,_) in enumerate(cells,29)]


def fade(memory,today):
    # Only surviving fields can be carried into tomorrow's accessible state.
    active=[]
    for m in memory:
        age=today-m['day']
        assert age>=1
        if age>=4:
            continue
        keys=('day','done')+ (('item',) if age<=2 else ())+ (('events',) if age==1 else ())
        active.append({key:m[key] for key in keys})
    return active


def summary(m,today,*,legacy=False):
    age=today-m['day']
    status='completed' if m['done'] else 'unfinished'
    item=m.get('item','supply')
    text=f"{stamp(m['day'])} ({age} day{'s' if age!=1 else ''} ago): {item} order {status}."
    events=m.get('events',[])
    if not legacy:
        # Day 36 carries the archived second-person wording into the next morning.
        events=[line.replace("You shipped ", "I shipped ", 1).replace("You checked inventory.", "I checked inventory.", 1)
                for line in events]
    return ' '.join([text,*events])


def episode(row,*,legacy=False):
    subject='You' if legacy else 'I'
    events=[]
    for i,a in enumerate(row['attempts']):
        r=a['result']
        if r['status']=='shipped':
            desc=f"{subject} shipped {r['item']} to the {r['destination']} room."
        elif r['status']=='inventory':
            desc=f"{subject} checked inventory."
        else:
            desc="No shipment left the depot."
        events.append(f"{8+i:02}:00 {desc}")
    return dict(day=row['order']['day'],item=row['order']['item'],done=row['attempts'][-1]['done'],events=events)


def messages(o,history,previous):
    n=o['day']
    user='Past experience\n'+'\n'.join(history)
    user+=f"\n\nToday: {stamp(n)} at {8+int(bool(previous)):02}:00 (day {n})\nSupply depot. Weather: {o['weather']}."
    if previous:
        user+='\nLast tool result: '+json.dumps(previous,sort_keys=True)
    user+=f"\n\nPlease send {o['item']} to the {o['room']} room."
    return [dict(role='system',content=SYSTEM),dict(role='user',content=user)]


def live_day(o,state,decide,*,legacy=False):
    assert state['day']+1==o['day']
    stock=state['stock'].copy()
    stock[o['item']]+=2
    memory=fade(state['memory'],o['day'])
    history=[summary(m,o['day'],legacy=legacy) for m in memory]
    attempts=[]
    prev=None
    for i in range(2):
        msg=messages(o,history,prev)
        turn=decide(msg)
        r=invoke(turn['text'],stock)
        done=r['status']=='shipped' and r['item']==o['item'] and r['destination']==o['room']
        prev=dict(**r,order='filled' if done else 'open')
        attempts.append(dict(messages=msg,turn=turn,result=prev,done=done,stock=stock.copy(),
                             time=f"{stamp(o['day'])}T{8+i:02}:00"))
        if done:
            break
    row=dict(order=o,attempts=attempts,history=history)
    if not legacy:
        row['memory_voice']='first'
    row['closing']=dict(day=o['day'],date=stamp(o['day']),stock=stock,memory=memory+[episode(row,legacy=legacy)])
    return row


def replay(o,state,row):
    turns=iter(a['turn'] for a in row['attempts'])
    assert live_day(o,state,lambda _:next(turns),legacy='memory_voice' not in row)==row
    return row['closing']
