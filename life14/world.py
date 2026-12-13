from copy import deepcopy
from random import Random
from life08.world import stamp,fade
from .library import COLORS,PLANTS,LEVELS,ROOMS,SEARCH,EXAMPLE,LIGHT,Call,catalog,invoke,json

SYSTEM="""You work at a campus depot and greenhouse. Complete this job in up to three calls.
Call one tool per turn using JSON with name and arguments.
deliver(item, destination) ships ink or paper to east or west. check_stock() reports supplies.
recall() reads my personal memory for a referenced date. ask_customer() asks for a room.
search_knowledge(query) searches team rooms and plant tags. find_example(query) searches accepted parcel and lighting examples.
Use red, blue, green, gold, mint, rose, fern or basil with an optional topic (team, plant, stamp or tag).
set_light(level) sets this tray to low or high. Match current examples by tag or stamp. Ignore retired records."""
PLAN={'team':[SEARCH,'deliver'],'stamp':[EXAMPLE,'deliver'],'plant':[SEARCH,EXAMPLE,LIGHT],
      'direct':['deliver'],'dated':['recall','deliver'],'missing':['ask_customer','deliver']}
SEEDS={'willow':1709,'alder':1721}


def campus(seed):
    rng=Random(seed)
    tags=list(COLORS)
    rng.shuffle(tags)
    def balanced(values):
        return sum((rng.sample(list(values),2) for _ in range(2)),[])
    rooms=balanced(ROOMS)
    byplant=balanced(LEVELS)
    levels=[byplant[tags.index(c)] for c in COLORS]
    return catalog(rooms,tags,levels,balanced(ROOMS))


def order(cards,day,kind,index,item='ink',lead='Please'):
    def current(key,topic):
        return next(c['text'] for c in cards if c['current'] and c['key']==key and c['topic']==topic)
    key=(PLANTS if kind=='plant' else COLORS)[index]
    tag=None
    target=ROOMS[index%2]
    if kind=='plant':
        tag=current(key,'plant').split()[-2]
        target=current(tag,'tag').split()[-2]
    if kind in ('team','stamp'):
        target=current(key,kind).split()[-2]
    return dict(kind=kind,key=key,day=day,item=item,lead=lead,tag=tag,target=target,
                past=day-1 if kind=='dated' else None,room=target,knows=kind=='missing')


def request(o):
    k,x,item=o['kind'],o['key'],o['item']
    verb=o['lead']
    if k=='plant':
        return f'{verb} set the light for the {x} plant.'
    dest={'team':f'to the {x} team','stamp':f'in a parcel with a {x} stamp',
          'direct':f"to the {o['room']} room",'missing':'to my room',
          'dated':f"to the same room as your shipment on {stamp(o['day']-1)}"}[k]
    return f'{verb} send {item} {dest}.'


def message(o,memory,history,mode='live'):
    dates=', '.join(stamp(m['day']) for m in memory) or 'none'
    lines=[f"Today: {stamp(o['day'])} at {o.get('hour',8)+len(history):02}:00 (day {o['day']})",
           'Personal memory dates: '+dates,*history,'']
    if mode=='rehearse':
        lines.append('Do this job from memory.')
    if mode=='test':
        lines.append('Use what you already know. Act from memory.')
    lines.append(request(o))
    return [dict(role='system',content=SYSTEM),dict(role='user',content='\n'.join(lines))]


def describe(r):
    s=r['status']
    if s=='shipped':
        return f"I shipped {r['item']} to the {r['destination']} room."
    if s=='light':
        return f"I set the light to {r['level']}."
    if s=='entry':
        return 'I found: '+' '.join(('Current: ' if c['current'] else 'Retired: ')+c['text'] for c in r['records'])
    if s=='customer':
        return 'I asked the customer. '+r['reply']
    if s=='memory':
        return 'I recalled: '+r['record']
    if s=='inventory':
        return 'I checked stock. '+str(r['stock'])
    return 'No tray is active.'


def episode(o,state,memory,cards,act,mode='live'):
    rows=[]
    history=[]
    for i in range(1 if mode=='test' else 3):
        msg=message(o,memory,history,mode)
        t=act(msg,i)
        if mode=='test' and json.loads(t['text'])['name'] not in ('deliver',LIGHT):
            rows.append(dict(messages=msg,turn=t,result=dict(status='disconnected'),done=False,event='No further calls.'))
            break
        r=invoke(t['text'],state,memory,o,cards)
        done=(r['status']=='light' and r['level']==o['target'] if o['kind']=='plant' else
              r==dict(status='shipped',item=o['item'],destination=o['target']))
        text=describe(r)
        history.append(f"{o.get('hour',8)+i:02}:00 "+text+(' Job complete.' if done else ' Job still open.'))
        rows.append(dict(messages=msg,turn=t,result=r,done=done,event=history[-1]))
        if done:
            break
    return dict(order=o,rows=rows)


def day_orders(cards,day):
    kind='plant' if day%2==0 else 'team'
    start=0 if day<55 else 2
    return [order(cards,day,kind,i,['ink','paper'][i%2]) for i in (start,start+1)]


def live_day(state,cards,act):
    state=deepcopy(state)
    n=state['day']+1
    memory=fade(state['memory'],n)
    jobs=[]
    events=[]
    for j,o in enumerate(day_orders(cards,n)):
        if o['kind']=='team':
            state['stock'][o['item']]+=2
        o['hour']=8+4*j
        ep=episode(o,state,memory,cards,act)
        jobs.append(ep)
        events.append('Job '+str(j+1)+': '+request(o))
        events.extend(a['event'] if a['result']['status']!='memory' else 'I consulted a memory.' for a in ep['rows'])
    memory.append(dict(day=n,item='campus',done=all(e['rows'][-1]['done'] for e in jobs),events=events))
    state.update(day=n,date=stamp(n),memory=memory)
    return dict(day=n,jobs=jobs,closing=state)


def replay(state,cards,row):
    turns=iter(a['turn'] for ep in row['jobs'] for a in ep['rows'])
    assert live_day(state,cards,lambda *_:next(turns))==row
    return row['closing']
