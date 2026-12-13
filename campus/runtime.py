"""Evidence and consequences are linked to calls, never inferred from a reward label."""
from copy import deepcopy
from life14.world import request,stamp,invoke,json,SEARCH,EXAMPLE,LIGHT
from life14.library import language
from life18.world import clock
from autoresearch.campus_review import require_ready

CALLS=tuple(language())
SYSTEM="""You are {name}. Use one JSON tool call with name and arguments.
Check current evidence before acting. A failed setting or shipment did not solve the task.
search_knowledge(query) finds plant tags and team rooms.
find_example(query) finds lighting by tag and destinations by stamp.
Query a plant or color with its topic. set_light(level) selects low or high.
deliver(item, destination) sends ink or paper east or west and consumes stock.
recall() reads personal memory. check_stock() checks supplies. ask_customer() asks for a room."""


def recall(memory,o):
    for m in reversed(memory):
        age=o['day']-m['day']
        if not 1<=age<=3 or (o['past'] and m['day']!=o['past']):
            continue
        events=m.get('events',[]) if age==1 else []
        # Retain whole terminal events, never a character prefix of the day.
        selected=[]
        for line in reversed(events):
            if len(line)<=200 and not line.startswith('I was assigned') and 'I was assigned this task' not in line:
                selected.insert(0,line)
                if len(selected)==3:
                    break
        return f"{stamp(m['day'])} ({age}d ago), "+('completed' if m['done'] else 'unfinished')+'. '+' '.join(selected)
    return 'No surviving memory.'


def expected(o,facts):
    k=o['kind']
    if k in ('plant','team','stamp') and k not in facts:
        return (EXAMPLE if k=='stamp' else SEARCH,o['key'],k)
    if k=='plant' and 'tag' not in facts:
        return EXAMPLE,facts['plant']['key_value'],'tag'
    if k=='dated' and 'memory' not in facts:
        return 'recall',None,None
    if k=='missing' and 'customer' not in facts:
        return 'ask_customer',None,None
    return (LIGHT if k=='plant' else 'deliver'),None,None


def validate(tok,msg,task,sim,raw=None):
    if raw is not None and raw not in CALLS:
        raise ValueError('Unregistered call')
    raw=raw or max(CALLS,key=lambda s:len(tok.encode(s,add_special_tokens=False)))
    return require_ready(tok,msg,task,raw,sim)


class Job:
    def __init__(self,k,o,cards,state,mem=(),source='protected',level=0,previous=None):
        if source not in ('protected','simulation','waking','foundation'):
            raise ValueError('Unknown origin')
        self._start=deepcopy((k,o,cards,state,mem,source,level,previous))
        self.k,self.o,self.cards,self.mem=k,o,cards,mem
        self.state=deepcopy(state) if source!='waking' else state
        self.source,self.level=source,level
        self.task=request(o)
        self.rows=[]
        self.facts={}
        self.carry=False
        if previous is not None:
            if not (source==previous.source=='simulation' and previous.o==o and previous.cards==cards):
                raise ValueError('Mismatched simulation')
            if 'plant' in previous.facts:
                self.facts['plant']=deepcopy(previous.facts['plant'])
                self.carry=True

    def messages(self):
        o=self.o
        if len(self.rows)>=10 or self.rows and self.rows[-1]['done']:
            raise ValueError('Job closed')
        s=SYSTEM.format(name=self.k.title())
        if self.source=='simulation':
            s+='\nPRACTICE SIMULATION. No waking changes.'
        lines=[f"{stamp(o['day'])} {clock(o,len(self.rows))} | {10-len(self.rows)} calls left"]
        if self.mem:
            lines.append('Memory dates: '+', '.join(stamp(m['day']) for m in self.mem if 1<=o['day']-m['day']<=3))
        if o['kind']=='plant' and not any(a['status']=='light' for a in self.rows):
            lines.append('Existing setting (unverified): '+self.state['lights'].get(o['key'],'unset'))
        for key,f in self.facts.items():
            lines.append(('Earlier simulation: ' if self.carry and key=='plant' else 'Evidence: ')+f['text'])
        if self.rows:
            a=self.rows[-1]
            lines.append('LAST ACTION\n'+a['raw'])
            lines.append('RESULT\n'+a['feedback'])
            if a['hint']:
                lines.append(a['hint'])
        failed={}
        for a in self.rows:
            if a['credit']=='failed':
                failed[a['raw']]=failed.get(a['raw'],0)+1
        for raw,n in failed.items():
            if raw==self.rows[-1]['raw']:
                lines.append(f'This action failed {n} time(s).')
            else:
                lines.append(f'Previously unsuccessful ({n}): '+raw)
        lines.append('CURRENT TASK\n'+self.task)
        return [dict(role='system',content=s),dict(role='user',content='\n'.join(lines))]

    def step(self,tok,act):
        msg=self.messages()
        sim=self.source=='simulation'
        validate(tok,msg,self.task,sim)
        turn=act(deepcopy(msg))
        raw=turn['text']
        stat=validate(tok,msg,self.task,sim,raw)
        name,key,topic=expected(self.o,self.facts)
        o=self.o
        r=invoke(raw,self.state,self.mem,o,self.cards)
        status=r['status']
        done=False
        useful=False
        feedback='No active tray.' if status=='no_tray' else 'Insufficient stock.'
        if status=='entry':
            records=[c for c in r['records'] if c['current']]
            match=next((c for c in records if c['source']==name and c['key']==key and c['topic']==topic),None)
            if match:
                self.facts[topic]=dict(text=match['text'],key_value=match['text'].split()[-2])
                useful=True
            feedback=' '.join(c['text'] for c in records if c!=match) or 'Record added above.'
        elif status=='light':
            done=r['level']==o['target']
            feedback='Monitor: suitable.' if done else 'Monitor: unsuitable. Task still open.'
        elif status=='shipped':
            done=o['kind']!='plant' and r['item']==o['item'] and r['destination']==o['target']
            feedback=('Delivered correctly.' if done else 'Delivery failed the assignment.')+' One unit consumed.'
        elif status=='memory':
            r['record']=recall(self.mem,o)
            feedback=r['record']
            if name=='recall' and any(room+' room' in feedback for room in ('east','west')):
                self.facts['memory']=dict(text=feedback)
                useful=True
                feedback='Memory shown above.'
        elif status=='inventory':
            feedback='Stock: '+str(r['stock'])
        elif status=='customer':
            feedback=r['reply']
            if name=='ask_customer' and o['knows']:
                self.facts['customer']=dict(text=feedback)
                useful=True
                feedback='Customer reply shown above.'
        evidence=done and name in ('deliver',LIGHT)
        credit='progress' if useful or evidence else 'unverified' if done else 'failed'
        if status=='entry' and not useful and any(c['text']==f['text'] for c in records for f in self.facts.values()):
            credit='redundant'
            feedback='Already recorded above.'
        hint=''
        if not done and self.level:
            hint='Check relevance.' if self.level==1 else ('Use the evidence above.' if useful else 'No new relevant evidence. Review the result before retrying.')
        row=dict(source=self.source,task=self.task,messages=msg,turn=turn,raw=raw,result=r,status=status,
                 credit=credit,feedback=feedback,hint=hint,done=done,evidence=evidence,tokens=stat['tokens'])
        self.rows.append(row)
        return row
