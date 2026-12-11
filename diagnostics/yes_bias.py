"""Exploratory, development-only paired chat-format diagnostic."""
import json, re, sys, time, hashlib
from pathlib import Path
sys.path.insert(0,str(Path('local_deps').resolve()))
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
ROOT=Path('models/SmolLM2-135M-Instruct'); OUT=Path('runs/yes-bias-diagnostic.json')
# Eight ordinary facts, balanced by label; examples are development-only.
cases=[('Is a dog an animal?', 'yes'), ('Is a dog a plant?', 'no'),
       ('Is water wet?', 'yes'), ('Is water made of wood?', 'no'),
       ('Can birds fly?', 'yes'), ('Can rocks fly by themselves?', 'no'),
       ('Is ice cold?', 'yes'), ('Is fire cold?', 'no')]
examples='Examples:\nQuestion: Is a cat an animal?\nAnswer: yes\nQuestion: Is a tree an animal?\nAnswer: no\n\n'
if OUT.exists(): raise ValueError('Preserve previous diagnostic')
torch.set_num_threads(2); torch.use_deterministic_algorithms(True)
tok=AutoTokenizer.from_pretrained(ROOT,local_files_only=True); model=AutoModelForCausalLM.from_pretrained(ROOT,local_files_only=True,dtype=torch.float32).cpu().eval(); rows=[]; start=time.monotonic()
for condition in ('plain','examples'):
 for i,(question,target) in enumerate(cases):
  prompt=(examples if condition=='examples' else '')+'Question: '+question+'\nStart your reply with yes or no.'
  inp=tok.apply_chat_template([{'role':'user','content':prompt}],tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt'); torch.manual_seed(810+i)
  with torch.inference_mode(): result=model.generate(**inp,max_new_tokens=50,temperature=.2,top_p=.9,do_sample=True)
  new=result[0,inp['input_ids'].shape[1]:]; raw=tok.decode(new,skip_special_tokens=True); m=re.match(r'^\s*(yes|no)\b',raw,re.I); parsed=m.group(1).lower() if m else 'invalid'
  row=dict(condition=condition,question=question,target=target,seed=810+i,raw=raw,predicted=parsed,input_tokens=inp['input_ids'].numel(),generated_tokens=new.numel()); rows.append(row); print(condition,question,target,repr(raw),flush=True)
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(dict(model=str(ROOT),weights_sha256=hashlib.sha256((ROOT/'model.safetensors').read_bytes()).hexdigest(),settings={'temperature':.2,'top_p':.9,'do_sample':True,'max_new_tokens':50,'assistant_prompt':True,'attention_mask':True},seconds=time.monotonic()-start,records=rows),indent=2),encoding='utf8')
