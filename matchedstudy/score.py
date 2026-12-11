import sys
from pathlib import Path
from autoresearch.runner import read,save
from .design import ARMS

def analyze(rows):
    def hits(arm,stage,indices,mode='system'):
        return sum(int(r[mode]['credit']) for r in rows if r['arm']==arm and r['stage']==stage and r['i'] in indices)
    scores={a:{str(s):{m:hits(a,s,range(4),m) for m in ('system','bare')} for s in range(3)} for a in ARMS}
    retention={}
    for a in ARMS:
        retention[a]={}
        for m in ('system','bare'):
            earlier=[r['i'] for r in rows if r['arm']==a and r['stage']==1 and r['i']<2 and r[m]['credit']]
            inherited=[r['i'] for r in rows if r['arm']==a and r['stage']==0 and r['i']>=4 and r[m]['credit']]
            retention[a][m]=dict(earlier_credited=len(earlier),earlier_retained=hits(a,2,earlier,m),inherited_credited=len(inherited),inherited_retained=hits(a,2,inherited,m))
    delta=scores['combined']['2']['system']-scores['frozen']['2']['system']
    ret=retention['combined']['system']
    passed=delta>0 and ret['earlier_credited']>0 and ret['earlier_retained']==ret['earlier_credited'] and ret['inherited_retained']==ret['inherited_credited']
    return dict(scores=scores,retention=retention,training_added_correct=delta,passed=passed)

def summary(data,lock):
    result=analyze(data['test'])
    assert data['analysis']==result
    brief=f"Training adds {result['training_added_correct']}/4 correct over matched frozen retrieval; prediction {result['passed']}."
    lines=['# LM-N03 review','',brief,'','| Arm | Stage | Retrieved correct | Unaided correct |','| --- | ---: | ---: | ---: |']
    for a,stages in result['scores'].items():
        for s,v in stages.items(): lines.append(f"| {a} | {s} | {v['system']}/4 | {v['bare']}/4 |")
    lines+=['','Legend: Arm identifies unchanged weights (frozen), replay training (combined), or current-only training (continued). Stage is before lessons (0), after locations (1), or after schedules (2). Correct columns count credited responses on four protected facts with identical retrieved lessons or with retrieval disconnected.','', 'Retention counts: '+str(result['retention']), '', 'One fresh library, one generation seed per query, two lessons. No general skill or long-term memory claim. Earlier retention is not applicable when no earlier answer earned credit.']
    return dict(passed=result['passed'],brief=brief), '\n'.join(lines)

if __name__=='__main__':
    root=Path(sys.argv[1]); data={p:read(root/f'{p}.json') for p in ('dev','test')}
    data['analysis']=analyze(data['test']); save(Path(sys.argv[2]),data)
