import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path('local_deps').resolve()))
import torch
from transformers import AutoTokenizer
from autoresearch.runner import read
from naturalstudy.prepare import fingerprints
from .config import *
from .data import cases,credit,labels
from .design import memory_for,schedule,request,request_key,lesson
from .score import analyze

def tensor_hash(state):
 h=hashlib.sha256()
 for key,value in sorted(state.items()): h.update(key.encode()); h.update(value.numpy().tobytes())
 return h.hexdigest()

def audit_phase(root,phase,records):
 expected={(w,a,s,i) for w in WORLDS[phase] for a in ARMS for s in range(LESSONS+1) for i in range(FACTS+CONTROLS)}
 assert len(records)==len(expected) and {(r['world'],r['arm'],r['stage'],r['i']) for r in records}==expected
 assert len({r['rest'] for r in records})==1
 assert len({r['after'] for r in records if r['stage']==0})==1
 tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
 for world in WORLDS[phase]:
  facts,controls=cases(phase,world); rows=facts+controls; cache=read(root/f'{phase}-w{world}-cache.json')
  selected=[r for r in records if r['world']==world]
  for r in selected:
   i=r['i']; stage=r['stage']; arm=r['arm']; row=rows[i]
   assert (r['question'],r['target'],r['seed'])==(row['question'],row['target'],seed(phase,world,i))
   assert r['parameters']==TOTAL and r['trainable']==(0 if arm=='frozen' else TRAINABLE)
   assert r['history']==schedule(arm,stage) and r['memory']==memory_for(facts,i,stage)
   assert r['memory_bytes']==(len(json.dumps(r['memory']).encode()) if r['memory'] else 0)
   for mode,context in (('bare',[]),('system',r['memory'])):
    result=r[mode]; payload=request(r['after'],context,r['question'],r['seed']); key=request_key(payload)
    assert result['cache_key']==key and cache[key]['request']==payload
    assert {k:v for k,v in result.items() if k not in ('credit','cache_key')}==cache[key]['output']
    assert result['credit']==credit(result['text'],row['target'],labels(facts,i) if i<FACTS else [row['target']])
    assert 0<result['generated_tokens']<=MAX_TOKENS
    ids=tok.apply_chat_template(payload['messages'],add_generation_prompt=True)
    assert len(ids)==result['input_tokens']
   if i==0:
    if arm=='frozen':
     assert not r['training_tokens'] and r['after']==next(x['after'] for x in selected if x['arm']=='frozen' and x['stage']==0)
    elif stage:
     ck=torch.load(root/f'{phase}-w{world}-{arm}-{stage}.pt',weights_only=True)
     assert tensor_hash(ck['layer'])==ck['after']==r['after']
     assert sum(t.numel() for t in ck['layer'].values())==TRAINABLE
     assert ck['history']==r['history'] and len(r['history'])==STEPS
     assert ck['before']==next(x['after'] for x in selected if x['arm']==arm and x['stage']==stage-1)
     tokens=sum(len(tok.apply_chat_template(lesson(facts[index]))) for index in r['history'])
     assert ck['tokens']==r['training_tokens']==tokens
  for stage in range(LESSONS+1):
   for i in range(FACTS+CONTROLS):
    group=[r for r in selected if r['stage']==stage and r['i']==i]
    assert len({json.dumps(r['memory'],sort_keys=True) for r in group})==1
    assert len({r['system']['input_tokens'] for r in group})==1
 return True
if __name__=='__main__':
 root=Path(sys.argv[1]); assert fingerprints()==read(root/'reference.json'); data=read(Path(sys.argv[2]))
 for phase in ('dev','test'): audit_phase(root,phase,data[phase])
 assert data['analysis']==analyze(data['test'])
 print('Sequence records, parameter accounting, cache contexts, schedules and checkpoint chains audited')
