from life18.world import (area,clock,request,stamp,fade,order,invoke,deepcopy,json,
                          select,metrics,adjust,outcome,prompt as base_prompt)


def prompt(k,o,mem,rows,facts,state,level,sim,carry):
    msg=base_prompt(k,o,mem,rows,facts,state,level,sim,carry)
    msg[0]['content']+='\nIf an action failed, check what changed before repeating it. Seek missing evidence or try a different approach.'
    return msg


def credit(rows,raw,signs,done,need):
    progress=all(signs)
    repeated=False
    for a in reversed(rows):
        if a['success']:
            break
        if a['turn']['text']==raw:
            repeated=True
            break
    # Reward new information, never reward part of a failed physical action.
    return dict(success=progress,repeat=repeated and not progress,
                factor=2 if repeated and not progress else 0.25 if done and not need else 1,
                signs=signs if progress else [False],joint=not progress)


def episode(k,o,state,mem,cards,level,act,sim=False,carry=None):
    facts={'plant':carry} if carry else {}
    rows=[]
    for i in range(10):
        msg=prompt(k,o,mem,rows,facts,state,level,sim,carry)
        turn=act(msg,i,bool(rows and not rows[-1]["success"]))
        r=invoke(turn['text'],state,mem,o,cards)
        if r['status']=='memory' and not o['past'] and mem:
            from life08.world import summary
            r['record']=' '.join(summary(x,o['day']) for x in reversed(mem))[:260]
        action,response,hint,signs,done,need=outcome(o,r,json.loads(turn['text']),facts,level)
        event=clock(o,i)+' '+action+' '+response[:125]
        response+=' '+('Task completed successfully.' if done else 'Task incomplete.')
        rows.append(dict(messages=msg,turn=turn,result=r,action=action,response=response,hint=hint,
                         done=done,event=event,evidence=need and done,**credit(rows,turn['text'],signs,done,need)))
        if done:
            break
    return dict(order=o,rows=rows,level=level,sim=sim,carry=carry,facts=facts)


def day(k,state,cards,levels,act):
    state=deepcopy(state)
    levels=levels.copy()
    d=state['day']+1
    mem=fade(state['memory'],d)
    jobs=[]
    events=[]
    i=d-69
    for o in (order(cards,d,'plant',(1,3,0,2)[i]),order(cards,d,('stamp','team')[i%2],i,('paper','ink')[i%2])):
        o['hour']=8+4*len(jobs)
        if area(o)=='Depot':
            state['stock'][o['item']]+=2
        ep=episode(k,o,state,mem,cards,levels[o['kind']],act)
        levels[o['kind']]=adjust(ep)
        jobs.append(ep)
        events.append(clock(o,0)+' I was assigned this task. '+request(o))
        events.extend(a['event'] if a['result']['status']!='memory' else 'I consulted a memory.' for a in ep['rows'])
        events.append(clock(o,len(ep['rows']))+(' I completed the task.' if metrics(ep)['done'] else ' My task remained unfinished.'))
    mem.append(dict(day=d,item='campus',done=all(metrics(e)['done'] for e in jobs),events=events))
    state.update(memory=mem,day=d,date=stamp(d))
    return dict(day=d,jobs=jobs,closing=state,levels=levels)


def practice(k,log,previous,cards,act):
    source=select(log,previous)
    row=log[-1]
    attempts=[]
    carry=None
    for i in range(2):
        o=dict(source['order'],day=row['day'],hour=18+2*i)
        ep=episode(k,o,deepcopy(row['closing']),[],cards,row['levels'][o['kind']],lambda msg,j,failed:act(msg,i,failed),True,carry)
        attempts.append(ep)
        carry=ep['facts'].get('plant')
    return dict(attempts=attempts,source_day=source['order']['day'],day=row['day'])

