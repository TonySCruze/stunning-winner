"""Development-only reproduction of publisher example, with raw outputs."""
import sys,json,time,hashlib,platform
from pathlib import Path
sys.path.insert(0,str(Path('local_deps').resolve()))
import torch,transformers
from transformers import AutoTokenizer,AutoModelForCausalLM
ROOT=Path('models/SmolLM2-135M-Instruct'); OUT=Path('runs/publisher-example-check.json')
if OUT.exists(): raise ValueError('Preserve existing diagnostic')
torch.set_num_threads(2); torch.use_deterministic_algorithms(True)
tok=AutoTokenizer.from_pretrained(ROOT,local_files_only=True); model=AutoModelForCausalLM.from_pretrained(ROOT,local_files_only=True,dtype=torch.float32).cpu().eval()
requests=['What is gravity?','What is the capital of France?','What is 2 plus 3?','What color is the sky on a clear day?','What is the opposite of hot?']
rows=[]; start=time.monotonic()
for prompt in requests:
 for format in ('card','assistant_mask'):
  for seed in (721,722):
   msgs=[{'role':'user','content':prompt}]
   if format=='card':
    chat=tok.apply_chat_template(msgs,tokenize=False); ids=tok.encode(chat,return_tensors='pt'); inputs={'input_ids':ids}
   else:
    inputs=tok.apply_chat_template(msgs,tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
   torch.manual_seed(seed)
   with torch.inference_mode(): out=model.generate(**inputs,max_new_tokens=50,temperature=.2,top_p=.9,do_sample=True)
   new=out[0,inputs['input_ids'].shape[1]:]; text=tok.decode(new,skip_special_tokens=True)
   row=dict(prompt=prompt,format=format,seed=seed,response=text,input_tokens=inputs['input_ids'].numel(),generated_tokens=new.numel()); rows.append(row)
   print(prompt,format,seed,repr(text),flush=True)
OUT.parent.mkdir(parents=True,exist_ok=True)
OUT.write_text(json.dumps(dict(model='HuggingFaceTB/SmolLM2-135M-Instruct',revision='12fd25f77366fa6b3b4b768ec3050bf629380bac',weights_sha256=hashlib.sha256((ROOT/'model.safetensors').read_bytes()).hexdigest(),parameters=sum(p.numel() for p in model.parameters()),python=platform.python_version(),torch=torch.__version__,transformers=transformers.__version__,generation={'temperature':.2,'top_p':.9,'do_sample':True,'max_new_tokens':50,'other':'model and Transformers defaults'},seconds=time.monotonic()-start,records=rows),indent=2),encoding='utf8')
