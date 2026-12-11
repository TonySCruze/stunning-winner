import json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path('local_deps').resolve()))
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
ROOT=Path('models/SmolLM2-135M-Instruct'); OUT=Path('runs/instruct-simple-diagnostic.json')
# Development-only cases; raw outputs preserved. Exact case-insensitive single-word
# matching, allowing final punctuation and whitespace, is the proposed strict score.
CASES=[('instruction','Say only the word blue.','blue'),('instruction','Say only the word red.','red'),('fruit','What color is a ripe banana? Answer in one word.','yellow'),('fruit','What color is a strawberry? Answer in one word.','red'),('association','In this task, dax means red. What color does dax mean? Answer in one word.','red'),('association','In this task, wug means blue. What color does wug mean? Answer in one word.','blue'),('association','The code for apple is zorp. What is the code for apple? Answer in one word.','zorp'),('association','The code for dog is mip. What is the code for dog? Answer in one word.','mip')]
if OUT.exists(): raise ValueError('Already exists')
torch.set_num_threads(2); torch.use_deterministic_algorithms(True); tok=AutoTokenizer.from_pretrained(ROOT,local_files_only=True); m=AutoModelForCausalLM.from_pretrained(ROOT,local_files_only=True,dtype=torch.float32).cpu().eval(); t=time.monotonic(); rows=[]
for i,(task,prompt,target) in enumerate(CASES):
 inputs=tok.apply_chat_template([{'role':'user','content':prompt}],add_generation_prompt=True,tokenize=True,return_dict=True,return_tensors='pt'); torch.manual_seed(601+i)
 with torch.inference_mode(): out=m.generate(**inputs,max_new_tokens=50,temperature=.2,top_p=.9,do_sample=True)
 new=out[0,inputs['input_ids'].shape[1]:]; raw=tok.decode(new,skip_special_tokens=True)
 rows.append(dict(task=task,prompt=prompt,target=target,raw=raw,seed=601+i,input_tokens=inputs['input_ids'].numel(),generated_tokens=new.numel()))
 print(task,repr(raw),flush=True)
OUT.write_text(json.dumps(dict(seconds=time.monotonic()-t,settings={'temperature':.2,'top_p':.9,'do_sample':True,'max_new_tokens':50,'attention_mask':True,'add_generation_prompt':True},records=rows),indent=2),encoding='utf8')
