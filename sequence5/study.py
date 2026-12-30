import sys,json,shutil,hashlib
from pathlib import Path
import torch
from autoresearch.runner import read,save,digest,committed
from naturalstudy.study import state_hash
from naturalstudy.prepare import fingerprints
from continualstudy.study import answer
from .config import *
from .data import cases,credit,labels
from .design import lesson,memory_for,schedule,request,request_key

def rest_hash(model,layer):
 skip={id(p) for p in layer.parameters()}; h=hashlib.sha256()
 for name,p in model.named_parameters():
  if id(p) not in skip: h.update(name.encode()); h.update(p.detach().numpy().tobytes())
 return h.hexdigest()

def run(root,phase):
 sys.path.insert(0,str(Path('local_deps').resolve()))
 from transformers import AutoTokenizer,AutoModelForCausalLM

 if phase not in WORLDS: raise ValueError('No extra fits authorized')
 if phase=='test':
  choice=Path('research/LM-N05-choices.json'); committed(choice)
  assert read(choice)['feasible'] and digest(choice)==read(root/'development.json')['decisions']
 assert fingerprints()==read(root/'reference.json')
 torch.set_num_threads(2); torch.use_deterministic_algorithms(True)
 tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
 records=[]
 for world in WORLDS[phase]:
  rows,controls=cases(phase,world); queries=rows+controls
  cachepath=root/f'{phase}-w{world}-cache.json'; cache=read(cachepath) if cachepath.exists() else {}
  for arm in ARMS:
   model=AutoModelForCausalLM.from_pretrained(MODEL,local_files_only=True,dtype=torch.float32)
   model.requires_grad_(False); layer=model.model.layers[-1]
   if arm!='frozen': layer.requires_grad_(True)
   assert sum(p.numel() for p in model.parameters())==TOTAL
   assert sum(p.numel() for p in model.parameters() if p.requires_grad)==(0 if arm=='frozen' else TRAINABLE)
   rest=rest_hash(model,layer); histories=[]
   for stage in range(LESSONS+1):
    before=state_hash(layer); history=[]; train_tokens=0
    path=root/f'{phase}-w{world}-{arm}-{stage}.pt'
    if stage and arm!='frozen':
     if path.exists():
      ck=read_checkpoint(path,before,layer); history=ck['history']; train_tokens=ck['tokens']
     else:
      assert shutil.disk_usage(root).free>1500000000
      opt=torch.optim.AdamW(layer.parameters(),lr=LR); model.train()
      for index in schedule(arm,stage):
       msgs=lesson(rows[index]); prefix=tok.apply_chat_template(msgs[:1],add_generation_prompt=True)
       ids=tok.apply_chat_template(msgs,return_tensors='pt'); assert ids[0,:len(prefix)].tolist()==prefix
       targets=ids.clone(); targets[:,:len(prefix)]=-100
       opt.zero_grad(); loss=model(input_ids=ids,labels=targets).loss
       loss.backward(); torch.nn.utils.clip_grad_norm_(layer.parameters(),1,error_if_nonfinite=True); opt.step()
       history.append(index); train_tokens+=ids.numel()
      tmp=path.with_suffix('.tmp'); torch.save(dict(before=before,after=state_hash(layer),layer=layer.state_dict(),history=history,tokens=train_tokens),tmp); tmp.replace(path)
    assert history==schedule(arm,stage)
    after=state_hash(layer)
    for i,row in enumerate(queries):
     memory=memory_for(rows,i,stage); rng=seed(phase,world,i)
     def sample(context):
      payload=request(after,context,row['question'],rng); key=request_key(payload)
      if key not in cache:
       cache[key]=dict(request=payload,output=answer(model,tok,context,row['question'],rng)); save(cachepath,cache)
      assert cache[key]['request']==payload
      result=dict(cache[key]['output']); result['cache_key']=key
      result['credit']=credit(result['text'],row['target'],labels(rows,i) if i<FACTS else [row['target']])
      return result
     bare=sample([]); aided=sample(memory) if memory else dict(bare)
     records.append(dict(world=world,arm=arm,stage=stage,i=i,question=row['question'],target=row['target'],seed=rng,history=history,training_tokens=train_tokens,after=after,bare=bare,system=aided,memory=memory,memory_bytes=len(json.dumps(memory).encode()) if memory else 0,parameters=TOTAL,trainable=0 if arm=='frozen' else TRAINABLE,rest=rest))
    save(root/f'{phase}-w{world}-{arm}-{stage}-records.json',records[-len(queries):])
    print(f'{phase} world {world} {arm} stage {stage} complete',flush=True)
   assert rest_hash(model,layer)==rest
   del model
  save(root/f'{phase}-partial.json',records)
 save(root/f'{phase}.json',records)

def read_checkpoint(path,before,layer):
 ck=torch.load(path,weights_only=True); assert ck['before']==before
 layer.load_state_dict(ck['layer']); assert state_hash(layer)==ck['after']; return ck
if __name__=='__main__': run(Path(sys.argv[1]),sys.argv[2])
