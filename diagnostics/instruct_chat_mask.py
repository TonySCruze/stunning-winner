import json, sys, time
from pathlib import Path
sys.path.insert(0,str(Path('local_deps').resolve()))
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from diagnostics.instruct_chat import CASES,QUESTIONS
OUT=Path('runs/instruct-chat-mask-diagnostic.json'); ROOT=Path('models/SmolLM2-135M-Instruct')
RULES={'even':'An integer is even exactly when its last digit is 0, 2, 4, 6, or 8.','greater':'Compare the integers numerically.','three':'An integer is divisible by three exactly when the sum of its decimal digits is divisible by three.'}
if OUT.exists(): raise ValueError('Diagnostic exists')
torch.set_num_threads(2); torch.use_deterministic_algorithms(True)
tok=AutoTokenizer.from_pretrained(ROOT,local_files_only=True); m=AutoModelForCausalLM.from_pretrained(ROOT,local_files_only=True,dtype=torch.float32).cpu().eval(); rows=[]; start=time.monotonic()
for arm in ('plain','instruction'):
 for i,(task,n) in enumerate(CASES):
  prompt=(RULES[task]+'\n' if arm=='instruction' else '')+QUESTIONS[task].format(n=n)
  inputs=tok.apply_chat_template([{'role':'user','content':prompt}],add_generation_prompt=True,tokenize=True,return_dict=True,return_tensors='pt')
  torch.manual_seed(501+i)
  with torch.inference_mode(): out=m.generate(**inputs,max_new_tokens=50,temperature=.2,top_p=.9,do_sample=True)
  new=out[0,inputs['input_ids'].shape[1]:]; raw=tok.decode(new,skip_special_tokens=True)
  target='yes' if (n%2==0 if task=='even' else n>330 if task=='greater' else n%3==0) else 'no'
  rows.append(dict(arm=arm,task=task,number=n,seed=501+i,prompt=prompt,raw=raw,target=target,input_tokens=inputs['input_ids'].numel(),generated_tokens=new.numel()))
  print(arm,task,n,repr(raw),flush=True)
OUT.write_text(json.dumps(dict(settings={'temperature':.2,'top_p':.9,'do_sample':True,'max_new_tokens':50,'attention_mask':True,'add_generation_prompt':True},seconds=time.monotonic()-start,records=rows),indent=2),encoding='utf8')
