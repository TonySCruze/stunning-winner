from copy import deepcopy
from life14.world import request,stamp,fade,order,PLAN,invoke,json,SEARCH,EXAMPLE,LIGHT
from life14.library import QUERIES
from life16.practice import select

SYSTEM="""You are {name}. You work at a campus depot and greenhouse.

HOW TO APPROACH A TASK
Understand the goal. Identify what you know and what is missing.
Use tools to investigate. Check whether observations apply to this job.
Apply relevant information. Observe consequences. If you make a mistake,
reconsider and try again. Actions affect your environment.

TOOLS
search_knowledge(query) looks up current plant tags or team rooms.
find_example(query) finds successful lighting by tag or delivery by stamp.
Use red, blue, green, gold, mint, rose, fern or basil with an optional topic (team, plant, stamp or tag).
set_light(level) sets this tray to low or high.
deliver(item, destination) ships ink or paper to east or west.
check_stock() reports supplies. recall() retrieves personal memories.
ask_customer() asks for a missing room.

INTERACTION
Use one JSON tool call with name and arguments per turn.
You have up to ten actions. Check the result before continuing."""


def area(o):
    return 'Greenhouse' if o['kind']=='plant' else 'Depot'


def clock(o,i):
    return f"{o.get('hour',8):02}:{5*i:02}"


def expected(o,facts):
    k=o['kind']
    if k in ('plant','team','stamp') and k not in facts:
        return PLAN[k][0],o['key'],k
    if k=='plant' and 'tag' not in facts:
        return EXAMPLE,facts['plant'],'tag'
    if k=='dated' and 'memory' not in facts:
        return 'recall',None,None
    return PLAN[k][-1],None,None


def prompt(k,o,mem,rows,facts,state,level,sim,carry):
    system=SYSTEM.format(name=k.title())
    if sim:
        system+='\nPRACTICE SIMULATION. Changes here do not affect waking life.'
    lines=[f"CURRENT DATE AND TIME\n{stamp(o['day'])} at {clock(o,len(rows))} (day {o['day']})",
           'CURRENT LOCATION\n'+area(o),'CURRENT TASK\n'+request(o),'TASK STATUS\nIncomplete']
    obs=[]
    if area(o)=='Greenhouse':
        obs=[f"Assigned plant: {o['key']}",'Plant tag: '+facts.get('plant','Unknown'),
             'Current lighting: '+state['lights'].get(o['key'],'Unset')]
    else:
        obs=['Item: '+o['item']]
        if o['kind'] in ('team','stamp'):
            obs.append(o['kind'].title()+': '+o['key'])
    if carry:
        obs.append('In my previous simulation I observed this plant tag: '+carry)
    obs.extend(list(dict.fromkeys(c['text'] for a in rows for c in a['result'].get('records',[]) if c['current'] and c['topic']!='plant'))[-5:])
    lines.append('CURRENT OBSERVATIONS\n'+'\n'.join(obs))
    if rows:
        last=rows[-1]
        lines.extend(['LAST ACTION\n'+last['action'],'ENVIRONMENTAL RESPONSE\n'+last['response']])
        if last['hint']:
            lines.append('GUIDANCE\n'+last['hint'])
    lines.append('RECENT ACTIONS\n'+('\n'.join(a['event'] for a in rows[-4:]) or 'None.'))
    lines.append('PERSONAL MEMORIES\n'+facts.get('memory','Available dates: '+(', '.join(stamp(x['day']) for x in mem) or 'none')))
    lines.append('ACTIONS REMAINING\n'+str(10-len(rows)))
    return [dict(role='system',content=system),dict(role='user',content='\n\n'.join(lines))]


def outcome(o,r,call,facts,level):
    name,args=call['name'],call['arguments']
    wanted,key,topic=expected(o,facts)
    s=r['status']
    need=name==wanted
    signs=[need]
    done=False
    action='I used '+name+'('+', '.join(args.values())+').'
    hint=''
    if s=='entry':
        parts=args['query'].split()
        records=[c for c in r['records'] if c['current']]
        response='Current records: '+' '.join(c['text'] for c in records)
        match=next((c for c in records if need and c['topic']==topic and c['key']==key),None)
        if need:
            signs.extend([parts[0]==key,len(parts)==1 or parts[1]==topic])
        if match:
            facts[topic]=match['text'].split()[-2] if topic in ('plant','tag') else match['text']
        if level==2:
            hint='This record matches the current task.' if match else 'This lookup adds no matching information for the current step.'
            if name==EXAMPLE and topic=='tag' and parts[0]!=key:
                hint=f"The example concerns {parts[0]}. The assigned plant has a {key} tag. These differ."
    elif s=='light':
        done=r['level']==o['target']
        signs=[True,done]
        response='Lighting changed to '+r['level']+'. Monitor reports '+('suitable.' if done else 'unsuitable.')
    elif s=='shipped':
        right=args['item']==o['item']
        room=args['destination']==o['target']
        done=area(o)=='Depot' and right and room
        if area(o)=='Depot':
            signs=[True,right,room]
        response=f"Shipped {args['item']} to {args['destination']}. Stock reduced."
        if not done:
            response+=' Assignment unfulfilled.'
    elif s=='memory':
        response=r['record'][:260]
        if o['past'] and response!='No surviving memory.':
            facts['memory']=response
        signs=[need and 'memory' in facts]
    elif s=='inventory':
        response='Stock: '+str(r['stock'])
    elif s=='customer':
        response=r['reply']
    else:
        response='No tray active.' if s=='no_tray' else 'Item unavailable.'
        signs=[False]
    if not done and level==1:
        hint='Check whether this result applies to your assignment.'
    if not done and level==2 and not hint:
        hint='Review this outcome against the assignment and reconsider what you still need.'
    return action,response,hint,signs,done,need


def episode(k,o,state,mem,cards,level,act,sim=False,carry=None):
    facts={'plant':carry} if carry else {}
    rows=[]
    for i in range(10):
        msg=prompt(k,o,mem,rows,facts,state,level,sim,carry)
        turn=act(msg,i)
        r=invoke(turn['text'],state,mem,o,cards)
        if r['status']=='memory' and not o['past'] and mem:
            from life08.world import summary
            r['record']=' '.join(summary(x,o['day']) for x in reversed(mem))[:260]
        action,response,hint,signs,done,need=outcome(o,r,json.loads(turn['text']),facts,level)
        event=clock(o,i)+' '+action+' '+response[:125]
        response+=' '+('Task completed successfully.' if done else 'Task incomplete.')
        rows.append(dict(messages=msg,turn=turn,result=r,action=action,response=response,hint=hint,
                         signs=signs,done=done,event=event,success=all(signs),evidence=need and done))
        if done:
            break
    return dict(order=o,rows=rows,level=level,sim=sim,carry=carry,facts=facts)


def metrics(ep):
    rows=ep['rows']
    done=rows[-1]['done']
    evidence=rows[-1]['evidence']
    error=any(not a['success'] for a in rows)
    helped=any(a['hint'] for a in rows[:-1])
    return dict(done=done,evidence=evidence,clean=evidence and not error,first=done and not error,
                recovery=done and error,assisted=done and error and helped,actions=len(rows))


def adjust(ep):
    m=metrics(ep)
    return max(0,min(2,ep['level']+int(not m['done'])-int(m['clean'])))


def day(k,state,cards,levels,act):
    state=deepcopy(state)
    levels=levels.copy()
    d=state['day']+1
    mem=fade(state['memory'],d)
    jobs=[]
    events=[]
    i=d-65
    for o in (order(cards,d,'plant',(1,3,0,2)[i]),order(cards,d,('stamp','team')[i%2],i,('paper','ink')[i%2])):
        o['hour']=8+4*len(jobs)
        if area(o)=='Depot':
            state['stock'][o['item']]+=2
        ep=episode(k,o,state,mem,cards,levels[area(o)],act)
        levels[area(o)]=adjust(ep)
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
        ep=episode(k,o,deepcopy(row['closing']),[],cards,row['levels'][area(o)],lambda msg,j:act(msg,i),True,carry)
        attempts.append(ep)
        carry=ep['facts'].get('plant')
    return dict(attempts=attempts,source_day=source['order']['day'],day=row['day'])
