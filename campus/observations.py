"""Separate observed consequences from executable actions."""
from .runtime import Job,clock,stamp,json


def describe_failure(a):
    r=a['result']
    if r['status']=='light':
        return f"The monitor rejected {r['level']} lighting as unsuitable."
    if r['status']=='shipped':
        return f"The {r['item']} shipment to {r['destination']} consumed one unit and did not satisfy the request."
    return a['feedback']


class ObservationJob(Job):
    def messages(self):
        super().messages()  # enforce closure
        system=f"""You are {self.k.title()}. Choose one tool in JSON with name and arguments.
search_knowledge(query) looks up a plant or team. find_example(query) looks up lighting by tag or delivery by stamp.
Use the plant or color and topic. set_light(level) accepts low or high. deliver(item, destination) ships ink or paper east or west.
recall() reads memory. ask_customer() asks the room. check_stock() checks supplies.
Use current records. If evidence is missing, look it up. Otherwise apply it."""
        if self.source=='simulation':
            system+='\nPRACTICE SIMULATION. No waking changes.'
        o=self.o
        lines=[f"Today: {stamp(o['day'])} at {clock(o,len(self.rows))}. {10-len(self.rows)} calls left."]
        if self.mem:
            lines.append('Available dates: '+', '.join(stamp(m['day']) for m in self.mem if 1<=o['day']-m['day']<=3))
        if o['kind']=='plant' and not any(a['status']=='light' for a in self.rows):
            lines.append('Unverified setting: '+self.state['lights'].get(o['key'],'unset'))
        failures={}
        for a in self.rows:
            if a['credit']=='failed':
                text=describe_failure(a)
                failures[text]=failures.get(text,0)+1
        for text,n in failures.items():
            lines.append(f'Unsuccessful ({n}): '+text)
        if self.rows:
            last=self.rows[-1]
            if last['credit']=='redundant':
                lines.append('The last lookup repeated an existing record.')
            if last['hint']:
                lines.append(last['hint'])
        for key,f in self.facts.items():
            lines.append(('Earlier simulation: ' if self.carry and key=='plant' else 'Current: ')+f['text'])
        lines.append(self.task)
        return [dict(role='system',content=system),dict(role='user',content='\n'.join(lines))]
