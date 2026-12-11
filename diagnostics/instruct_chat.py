"""Development-only instruction-model chat diagnostic; no protected evaluation data."""
import json, sys, time, hashlib
from pathlib import Path
sys.path.insert(0, str(Path('local_deps').resolve()))
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT=Path('models/SmolLM2-135M-Instruct')
OUT=Path('runs/instruct-chat-diagnostic.json')
CASES=[('even', n) for n in (301,302,307,308)] + [('greater',n) for n in (321,329,331,339)] + [('three',n) for n in (342,343,345,346)]
QUESTIONS={'even':'Is {n} an even number? Answer yes or no.', 'greater':'Is {n} greater than 330? Answer yes or no.', 'three':'Is {n} divisible by three? Answer yes or no.'}

def main():
    if OUT.exists(): raise ValueError('Diagnostic exists; preserve it')
    torch.set_num_threads(2); torch.use_deterministic_algorithms(True)
    tokenizer=AutoTokenizer.from_pretrained(ROOT,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(ROOT,local_files_only=True,dtype=torch.float32).cpu().eval()
    start=time.monotonic(); records=[]
    for i,(task,n) in enumerate(CASES):
        prompt=QUESTIONS[task].format(n=n)
        formatted=tokenizer.apply_chat_template([{'role':'user','content':prompt}], tokenize=False)
        inputs=tokenizer.encode(formatted,return_tensors='pt')
        torch.manual_seed(501+i)
        with torch.inference_mode():
            generated=model.generate(inputs,max_new_tokens=50,temperature=0.2,top_p=0.9,do_sample=True)
        new=generated[0,inputs.shape[1]:]
        response=tokenizer.decode(new,skip_special_tokens=True)
        target=('yes' if (n%2==0 if task=='even' else n>330 if task=='greater' else n%3==0) else 'no')
        records.append(dict(task=task,number=n,seed=501+i,prompt=prompt,chat=formatted,raw=response,target=target,input_tokens=inputs.numel(),generated_tokens=new.numel()))
        print(i+1,task,n,repr(response),flush=True)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    value=dict(model='HuggingFaceTB/SmolLM2-135M-Instruct',revision='12fd25f77366fa6b3b4b768ec3050bf629380bac',weights_sha256=hashlib.sha256((ROOT/'model.safetensors').read_bytes()).hexdigest(),parameters=sum(p.numel() for p in model.parameters()),sampling={'max_new_tokens':50,'temperature':0.2,'top_p':0.9,'do_sample':True,'other_settings':'model and Transformers defaults'},seconds=time.monotonic()-start,records=records)
    OUT.write_text(json.dumps(value,indent=2),encoding='utf8')
if __name__=='__main__': main()
