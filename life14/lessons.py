from .world import *


def intended(o,i):
    name=PLAN[o['kind']][i]
    args={}
    if name==SEARCH:
        args=dict(query=o['key']+' '+o['kind'])
    if name==EXAMPLE:
        args=dict(query=o['tag']+' tag' if o['tag'] else o['key']+' stamp')
    if name==LIGHT:
        args=dict(level=o['target'])
    if name=='deliver':
        args=dict(item=o['item'],destination=o['target'])
    return Call(name=name,arguments=args).model_dump_json()


def sandbox():
    return dict(stock=dict(ink=5,paper=5),lights={})


def practice(cards,day,kind,i):
    o=order(cards,day,kind,i,['ink','paper'][i%2])
    memory=[dict(day=day-1,item=o['item'],done=True,events=[f"08:00 I shipped {o['item']} to the {o['room']} room."])] if kind=='dated' else []
    return o,memory


def lessons():
    for j in range(2):
        cards=catalog(ROOMS[::1-2*j]*2,COLORS[2*j:]+COLORS[:2*j],LEVELS[::1-2*j]*2,ROOMS[::-1+2*j]*2)
        for kind in PLAN:
            for i in range(4 if kind in ('team','plant','stamp') else 1):
                o,mem=practice(cards,20+j,kind,i if kind in ('team','plant','stamp') else j)
                ep=episode(o,sandbox(),mem,cards,lambda _,step:dict(text=intended(o,step)))
                assert ep['rows'][-1]['done']
                for a in ep['rows']:
                    yield dict(messages=a['messages'],turn=a['turn'],reason='Use the current matching record. Disregard retired entries and unrelated topics.')


def nightly(row):
    for ep in row['jobs']:
        end=ep['rows'][-1]['done']
        for a in ep['rows']:
            terminal=a['result']['status'] in ('light','shipped','no_tray')
            yield dict(messages=a['messages'],turn=dict(text=a['turn']['text']),success=a['done'] if terminal else end,mode='actual')
            if terminal:
                yield dict(messages=message(ep['order'],[],[],'rehearse'),turn=dict(text=a['turn']['text']),
                           success=a['done'],mode='rehearsal')
