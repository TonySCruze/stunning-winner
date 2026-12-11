import json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path('local_deps').resolve()))
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
ROOT=Path('models/SmolLM2-135M-Instruct'); OUT=Path('runs/yes-format-diagnostic.json')
cases=[('Is a dog an animal?', 'yes'),('Is a dog a plant?', 'no'),('Is water wet?', 'yes'),('Is water made of wood?', 'no'),('Can birds fly?', 'yes'),('Can rocks fly by themselves?', 'no'),('Is ice cold?', 'yes'),('Is fire cold?', 'no')]
if OUT.exists(): raise ValueError('Preserve prior diagnostic')
torch.set_num_threads(2);torch.use_deterministic_algorithms(True); t=AutoTokenizer.from_pretrained(ROOT,local_files_only=True); m=AutoModelForCausalLM.from_pretrained(ROOT,local_files_only=True,dtype=torch.float32).cpu().eval(); rows=[]; start=time.monotonic()
for mode in ('bare','explain'):
 for i,(q,target) in enumerate(cases):
  content=q+(' Explain briefly.' if mode=='explain' else '')
  inp=t.apply_chat_template([{'role':'user','content':content}],tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt');torch.manual_seed(810+i)
  with torch.inference_mode(): out=m.generate(**inp,max_new_tokens=50,temperature=.2,top_p=.9,do_sample=True)
  new=out[0,inp['input_ids'].shape[1]:]; raw=t.decode(new,skip_special_tokens=True)
  rows.append(dict(condition=mode,question=q,target=target,seed=810+i,raw=raw,input_tokens=inp['input_ids'].numel(),generated_tokens=new.numel()));print(mode,q,repr(raw),flush=True)
OUT.write_text(json.dumps(dict(settings={'temperature':.2,'top_p':.9,'do_sample':True,'max_new_tokens':50,'assistant_prompt':True,'attention_mask':True},seconds=time.monotonic()-start,records=rows),indent=2),encoding='utf8')
