from life19.prepare import Path,sys,read,save,Store,digest,SEEDS,wrong,fixture,sandbox,intended,campus
from life19.world import prompt,invoke,outcome,clock,json
from life14.world import request
from life14.library import language
from copy import deepcopy

ARMS=('original','history','last','brief')
ROOT=Path('runs/LIFE-19')


def meta():
    choices=read(Path('research/LIFE-19-choices.json'))
    out={}
    for k in SEEDS:
        active=read(ROOT/k/'active.json')
        assert active['state']['day']==72 and active['sha']==choices[k]['endpoints']['final']
        out[k]=Store(ROOT/k).checkpoint(active['sha']).name
    return out


def variants(msg):
    system,user=[m['content'] for m in msg]
    blocks=user.split('\n\n')
    task=next(b for b in blocks if b.startswith('CURRENT TASK\n'))
    for arm in ARMS:
        s=system
        parts=blocks.copy()
        if arm in ('history','brief'):
            for i,b in enumerate(parts):
                if b.startswith('RECENT ACTIONS\n') and 'LAST ACTION\n' in user:
                    events=b.splitlines()[1:]
                    # Only tested on identical physical retries, never discard distinct evidence.
                    assert len(set(e[6:] for e in events))==1
                    parts[i]='Attempts of this action so far: '+str(len(events))
        if arm in ('last','brief'):
            parts.remove(task)
            parts.append(task)
        if arm=='brief':
            s=system.split('. You work')[0]+""". Complete the campus job. Check evidence and reconsider failed actions.
Use one JSON call with name and arguments per turn, ten calls maximum.
search_knowledge(query): plant tags or team rooms.
find_example(query): lighting by tag or destination by stamp.
Query red, blue, green, gold, mint, rose, fern or basil with optional topic (tag, stamp, team, plant).
set_light(level): low or high. deliver(item, destination): ink or paper to east or west.
check_stock(): supplies. recall(): personal memories. ask_customer(): missing room."""
            parts=[b.replace('\n',': ',1) for b in parts if b!=task]+[task]
        yield arm,[dict(role='system',content=s),dict(role='user',content='\n\n'.join(parts))]


def cases(k,dev=False):
    cards=campus(2719 if dev else 2729)
    for kind,i,n,light in ([(kind,i,n,None) for i,kind in enumerate(('plant','plant','stamp','team')) for n in (1,4)]
                             +[('plant',i,0,v) for i in range(4) for v in ('low','high')]
                             +[('stamp',2,0,None),('team',3,0,None)]):
        o,mem=fixture(cards,43 if dev else 109,kind,i)
        o['lead']='Please' if dev else 'Kindly'
        state=sandbox()
        if light:
            state['lights'][o['key']]=light
        rows=[]
        facts={}
        for j in range(n):
            raw=wrong(o)
            r=invoke(raw,state,mem,o,cards)
            action,response,hint,_,done,_=outcome(o,r,json.loads(raw),facts,0)
            assert not done
            rows.append(dict(result=r,action=action,response=response+' Task incomplete.',hint=hint,
                             event=clock(o,j)+' '+action+' '+response[:125]))
        base=prompt(k,o,mem,rows,facts,state,0,False,None)
        yield dict(order=o,retries=n,light=light,failed=wrong(o) if n else None),dict(variants(base))


def reviews():
    for j,(case,msgs) in enumerate(cases('willow',True)):
        if j in (0,1,4,6,8,16,17):
            for arm,msg in msgs.items():
                yield str(j)+arm,msg,intended(case['order'],0)


def validate():
    f=read(Path('research/PA-03-prompts.json'))['families']
    for key,msg,ref in reviews():
        assert [x['content'] for x in msg]==[f[key]['system'],f[key]['user']]
        assert ref==f[key]['reference_response']


if __name__=='__main__':
    validate()
    save(Path(sys.argv[1])/'meta.json',meta())

