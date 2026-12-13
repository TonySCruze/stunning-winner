from life14.world import (order,episode,stamp,fade,deepcopy,request,SEARCH,EXAMPLE,
                          COLORS,ROOMS,LEVELS,catalog,PLAN,json)
from life14.lessons import intended,sandbox,practice,lessons as basics
from random import Random

SEEDS={'willow':1907,'alder':1913}


def jobs_for_day(cards,day):
    i=day-57
    plant=order(cards,day,'plant',i)
    depot=order(cards,day,('team','stamp','team','stamp')[i],i,['paper','ink'][i%2])
    return [plant,depot] if i%2==0 else [depot,plant]


def lessons():
    yield from basics()
    for shift in range(4):
        tags=COLORS[shift:]+COLORS[:shift]
        levels=[LEVELS[(j//2+shift)%2] for j in range(4)]
        cards=catalog(ROOMS*2,tags,levels,ROOMS*2)
        for i in range(4):
            d=31+shift
            o=dict(order(cards,d,'plant',i),hour=8+4*(shift%2))
            mem=[dict(day=d-age,item='campus',done=True) for age in (3,2,1)]
            ep=episode(o,sandbox(),mem,cards,lambda _,n:dict(text=intended(o,n)))
            assert ep['rows'][-1]['done']
            for a in ep['rows']:
                yield dict(messages=a['messages'],turn=a['turn'],
                           reason='Use the current plant tag to find the matching lighting example before setting the tray.')


def credit(ep):
    o=ep['order']
    seen=set()
    for a in ep['rows']:
        r=a['result']
        ok=a['done']
        reason='physical outcome'
        if r['status']=='entry':
            matches=[c for c in r['records'] if c['current'] and
                     ((c['topic']==o['kind'] and c['key']==o['key']) or
                      (o['kind']=='plant' and c['topic']=='tag' and c['key']==o['tag'] and 'plant' in seen))]
            ok=bool(matches) and matches[0]['topic'] not in seen
            reason='new relevant record' if ok else 'unrelated, premature or repeated query'
            if ok:
                seen.add(matches[0]['topic'])
        elif r['status'] in ('customer','memory','inventory'):
            ok=False
            reason='no requested date, known customer room or stock requirement'
        yield dict(messages=a['messages'],turn=dict(text=a['turn']['text']),success=ok,reason=reason)


def experiences(row):
    return [a for ep in row['jobs'] for a in credit(ep)]


def batches(log,k):
    current=experiences(log[-1])
    past=[a for row in log[:-1] for a in experiences(row)]
    rng=Random(SEEDS[k]+log[-1]['day'])
    # All decisions enter. Prior episodes are sampled without reference to their outcome.
    old=rng.sample(past,4)
    practice_rows=list(lessons())
    old+=rng.sample(practice_rows[:66],5)+rng.sample(practice_rows[66:],3)
    return {'replay':current+old,'recent':current+[current[i%len(current)] for i in range(len(old))]}


def live_day(state,cards,act):
    state=deepcopy(state)
    n=state['day']+1
    memory=fade(state['memory'],n)
    jobs=[]
    events=[]
    for j,o in enumerate(jobs_for_day(cards,n)):
        if o['kind']!='plant':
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
