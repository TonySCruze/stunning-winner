from copy import deepcopy
from life14.world import message,describe,invoke,fade,order,episode,stamp,json
from life15.campus import credit,experiences,lessons
from random import Random
from .prepare import SEEDS


def jobs(cards,d):
    i=d-61
    return [order(cards,d,'plant',(3-i)%4),
            order(cards,d,('stamp','team','stamp','team')[i],(1,2,3,0)[i],('paper','ink')[i%2])]


def live_day(state,cards,act):
    state=deepcopy(state)
    n=state['day']+1
    mem=fade(state['memory'],n)
    events=[]
    log=[]
    for i,o in enumerate(jobs(cards,n)):
        o['hour']=8+4*i
        if o['kind']!='plant':
            state['stock'][o['item']]+=2
        ep=episode(o,state,mem,cards,act)
        log.append(ep)
        events.append(ep['rows'][0]['messages'][1]['content'].splitlines()[-1])
        events.extend(a['event'] if a['result']['status']!='memory' else 'I consulted a memory.' for a in ep['rows'])
    mem.append(dict(day=n,item='campus',done=all(e['rows'][-1]['done'] for e in log),events=events))
    state.update(day=n,date=stamp(n),memory=mem)
    return dict(day=n,jobs=log,closing=state)


def select(log,previous):
    # Only use job outcomes, never scores or hidden targets, to schedule practice.
    candidates={}
    for row in log:
        for ep in row['jobs']:
            o=ep['order']
            candidates[(o['kind'],o['key'])]=ep
    def rank(pair):
        key,ep=pair
        return (ep['rows'][-1]['done'],previous.count(key),-ep['order']['day'],key)
    return min(candidates.items(),key=rank)[1]


def run_practice(log,previous,cards,act):
    source=select(log,previous)
    original=source['order']
    state=log[-1]['closing']
    o=dict(original,day=state['day'],hour=20)
    attempts=[]
    note=''
    for attempt in range(2):
        sim=deepcopy(state)
        rows=[]
        history=[]
        ep=dict(order=o,rows=rows)
        for i in range(3):
            msg=message(dict(o,hour=18+3*attempt),[],history)
            msg[0]['content']+='\nSimulated practice only. These actions do not change my waking campus.'
            msg[1]['content']='PRACTICE SIMULATION\n'+note+msg[1]['content']
            turn=act(msg,attempt,i)
            r=invoke(turn['text'],sim,[],o,cards)
            done=(r['status']=='light' and r['level']==o['target'] if o['kind']=='plant' else
                  r==dict(status='shipped',item=o['item'],destination=o['target']))
            event=describe(r)+(' Job complete.' if done else ' Job still open.')
            a=dict(messages=msg,turn=turn,result=r,event=event,done=done,
                   stock=sim['stock'].copy(),lights=sim['lights'].copy())
            rows.append(a)
            c=list(credit(ep))[-1]
            reward=1 if c['success'] else -1
            a.update(reward=reward,reason=c['reason'],source='simulation')
            history.append(f"{event} Feedback {reward:+d} ({c['reason']}).")
            if done:
                break
        attempts.append(ep)
        note='In my previous simulation: '+' '.join(history)[-550:]+'\nThe simulated state has reset.\n'
    return dict(day=state['day'],source_day=original['day'],original_done=source['rows'][-1]['done'],
                attempts=attempts)


def replay(state,cards,row,log,previous,sim):
    actions=iter(a['turn'] for ep in row['jobs'] for a in ep['rows'])
    assert live_day(state,cards,lambda *_:next(actions))==row
    actions=iter(a['turn'] for ep in sim['attempts'] for a in ep['rows'])
    assert run_practice(log+[row],previous,cards,lambda *_:next(actions))==sim
    return row['closing']


def training(log,sim,k):
    rng=Random(SEEDS[k]+log[-1]['day'])
    prior=[a for r in log[:-1] for a in experiences(r)]
    examples=list(lessons())
    awake=(experiences(log[-1])+rng.sample(prior,4)+rng.sample(examples[:66],5)+rng.sample(examples[66:],3))
    imagined=[dict(messages=a['messages'],turn=dict(text=a['turn']['text']),success=a['reward']==1)
              for ep in sim['attempts'] for a in ep['rows']]
    return awake,imagined
