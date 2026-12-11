import sys,re
from pathlib import Path
from autoresearch.runner import read,save
from .config import *
from .data import cases

def analyze(rows):
 worlds={}
 for world in sorted({r['world'] for r in rows}):
  subset=[r for r in rows if r['world']==world]
  models={}
  for arm in ARMS:
   def hit(stage,i,mode='bare'):
    return next(r[mode]['credit'] for r in subset if r['arm']==arm and r['stage']==stage and r['i']==i)
   baseline_controls=[i for i in range(FACTS,FACTS+CONTROLS) if hit(0,i)]
   stages=[]
   for stage in range(LESSONS+1):
    current=range(2*(stage-1),2*stage) if stage else []
    old=range(2*(stage-1)) if stage else []
    old_credited=[i for i in old if hit(stage-1,i)]
    words={r['target'].lower() for r in subset if r['i']<FACTS}
    intrusions=sum(bool(set(re.findall(r'[a-z]+',r['bare']['text'].lower()))&words) for r in subset if r['arm']==arm and r['stage']==stage and r['i']>=FACTS)
    stages.append(dict(stage=stage,seen=2*stage,bare=sum(hit(stage,i) for i in range(FACTS)),system=sum(hit(stage,i,'system') for i in range(FACTS)),seen_bare=sum(hit(stage,i) for i in range(2*stage)),current_correct=sum(hit(stage,i) for i in current),current_gained=sum(hit(stage,i) and not hit(stage-1,i) for i in current),old_credited=len(old_credited),old_lost=sum(not hit(stage,i) for i in old_credited),inherited_baseline=len(baseline_controls),inherited_retained=sum(hit(stage,i) for i in baseline_controls),control_correct=sum(hit(stage,i) for i in range(FACTS,FACTS+CONTROLS)),control_label_intrusions=intrusions))
   early=[i for i in range(4) if hit(2,i) and not hit(0,i)]
   models[arm]=dict(stages=stages,early_acquired=len(early),early_retained=sum(hit(4,i) for i in early),final_facts=[bool(hit(4,i)) for i in range(FACTS)])
  combined=models['combined']; frozen=models['frozen']
  passed=(combined['stages'][4]['bare']>combined['stages'][2]['bare'] and combined['stages'][4]['bare']>frozen['stages'][4]['bare'] and sum(s['current_gained'] for s in combined['stages'][3:])>0 and combined['early_retained']>0)
  worlds[str(world)]=dict(arms=models,passed=passed)
 count=sum(w['passed'] for w in worlds.values())
 return dict(worlds=worlds,worlds_passed=count,passed=count>=2)

def feasible(rows):
 a=analyze(rows)['worlds']['0']['arms']
 return a['combined']['stages'][1]['current_gained']>0 and a['frozen']['stages'][0]['control_correct']>=2

def summary(data,lock):
 a=analyze(data['test']); assert a==data['analysis'] and lock['feasible']
 brief=f"LM-N05 cumulative-learning prediction passed in {a['worlds_passed']}/3 fresh worlds; overall {a['passed']}."
 lines=['# LM-N05 review','',brief,'','| World | Arm | Unaided trajectory | Final retrieved | Early facts retained | Final inherited retained |','| --- | --- | --- | ---: | ---: | ---: |']
 for w,record in a['worlds'].items():
  for arm,values in record['arms'].items():
   stages=values['stages']; trajectory=' / '.join(str(s['bare']) for s in stages); last=stages[-1]
   lines.append(f"| {w} | {arm} | {trajectory} | {last['system']}/8 | {values['early_retained']}/{values['early_acquired']} | {last['inherited_retained']}/{last['inherited_baseline']} |")
 lines+=['','Legend: World is a fresh protected fictional center. Arm is unchanged, replay-trained (combined), or current-only trained. Unaided trajectory counts correct answers among eight fixed questions at stages zero through four; only two additional facts are taught per stage. Final retrieved counts correct answers after four lessons with identical entity-selected taught exchanges. Early facts retained counts facts newly correct after lesson two that remain correct after lesson four. Final inherited retained counts baseline-credited unrelated probes still credited after four lessons; zero denominators are not applicable.','', 'Every stage new gain, old loss, inherited change, raw output and external cost remains in the evidence. Three worlds do not establish population reliability or indefinite learning.']
 return dict(passed=a['passed'],brief=brief),'\n'.join(lines)
if __name__=='__main__':
 root=Path(sys.argv[1]); data={phase:read(root/f'{phase}.json') for phase in ('dev','test')}
 data['analysis']=analyze(data['test']); save(Path(sys.argv[2]),data)
