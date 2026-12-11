import sys
from pathlib import Path
from autoresearch.runner import read,save
from matchedstudy.score import analyze as recall_analysis

def gained_earlier(rows,arm):
    base={r['i'] for r in rows if r['arm']=='frozen' and r['stage']==0 and r['i']<2 and r['bare']['credit']}
    return [r['i'] for r in rows if r['arm']==arm and r['stage']==1 and r['i']<2 and r['bare']['credit'] and r['i'] not in base]

def feasible(rows):
    return len(gained_earlier(rows,'combined'))>0

def analyze(rows):
    result=recall_analysis(rows)
    gains=gained_earlier(rows,'combined')
    retained=[r['i'] for r in rows if r['arm']=='combined' and r['stage']==2 and r['i'] in gains and r['bare']['credit']]
    new_gain=sum(int(r['bare']['credit']) for r in rows if r['arm']=='combined' and r['stage']==2 and r['i'] in (2,3))-sum(int(r['bare']['credit']) for r in rows if r['arm']=='frozen' and r['stage']==2 and r['i'] in (2,3))
    delta=result['scores']['combined']['2']['bare']-result['scores']['frozen']['2']['bare']
    result.update(gained_earlier=gains,gained_earlier_retained=retained,new_fact_gain=new_gain,unaided_training_added_correct=delta,passed=bool(retained) and new_gain>0 and delta>0)
    return result

def summary(data,lock):
    result=analyze(data['test'])
    assert data['analysis']==result
    assert lock['feasible']
    brief=f"Unaided replay training adds {result['unaided_training_added_correct']}/4; retained {len(result['gained_earlier_retained'])}/{len(result['gained_earlier'])} newly acquired earlier facts; prediction {result['passed']}."
    lines=['# LM-N04 review','',brief,'','| Arm | Stage | Retrieved correct | Unaided correct |','| --- | ---: | ---: | ---: |']
    for a,stages in result['scores'].items():
        for s,v in stages.items(): lines.append(f"| {a} | {s} | {v['system']}/4 | {v['bare']}/4 |")
    lines+=['','Legend: Arm identifies unchanged weights (frozen), replay training (combined), or current-only training (continued). Stage is before lessons (0), after locations (1), or after schedules (2). Correct columns count credited responses on four protected facts with identical retrieved exchanges or retrieval disconnected.','', 'Retention counts: '+str(result['retention']), '', 'Two lessons and one world per split; one generation seed per query. Lexical credits are not full-response quality. Report lost earlier and inherited answers even when the directional prediction passes.']
    return dict(passed=result['passed'],brief=brief),'\n'.join(lines)

if __name__=='__main__':
    root=Path(sys.argv[1]); data={p:read(root/f'{p}.json') for p in ('dev','test')}
    data['analysis']=analyze(data['test']); save(Path(sys.argv[2]),data)
