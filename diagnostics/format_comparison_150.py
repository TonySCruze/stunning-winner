"""One-shot exploratory comparison, locked by format-diagnostic-150-protocol.md."""
import hashlib,json,re,sys,time
from pathlib import Path
sys.path.insert(0,str(Path('local_deps').resolve()))
import torch,transformers
from transformers import AutoTokenizer,AutoModelForCausalLM
ROOT=Path('models/SmolLM2-135M-Instruct'); OUT=Path('runs/format-diagnostic-150/results.json'); PART=OUT.with_name('partial.json')
HASH='5af571cbf074e6d21a03528d2330792e532ca608f24ac70a143f6b369968ab8c'
CASES=[('Is a cat a mammal?', 'yes'),('Is a table a living animal?', 'no'),('Does a bicycle have wheels?', 'yes'),('Is a spoon a planet?', 'no'),('Do trees have roots?', 'yes'),('Can a brick breathe?', 'no'),('Is the Moon a natural satellite of Earth?', 'yes'),('Is a salmon a kind of tree?', 'no'),('Is snow made of frozen water?', 'yes'),('Is a square a circle?', 'no'),('Do humans normally have two hands?', 'yes'),('Is Paris in Japan?', 'no')]

def parse(raw):
    s=raw.lstrip()
    s=re.sub(r'^(?:\*\*Answer:\*\*|Answer:|##\s*Answer\s*:?)\s*','',s,count=1,flags=re.I)
    m=re.match(r'^(yes|no)\b',s,re.I)
    return m.group(1).lower() if m else 'unclassified'

def main():
    if OUT.exists() or PART.exists(): raise ValueError('Prior output exists; inspect it before resuming')
    digest=hashlib.sha256((ROOT/'model.safetensors').read_bytes()).hexdigest()
    if digest != HASH: raise ValueError('Model hash mismatch')
    torch.set_num_threads(2); torch.use_deterministic_algorithms(True)
    tokenizer=AutoTokenizer.from_pretrained(ROOT,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(ROOT,local_files_only=True,dtype=torch.float32).cpu().eval()
    count=sum(p.numel() for p in model.parameters())
    if count!=134515008: raise ValueError('Unexpected parameter count')
    records=[];start=time.monotonic();OUT.parent.mkdir(parents=True,exist_ok=True)
    for condition in ('plain','markdown'):
      for i,(question,target) in enumerate(CASES):
       for seed_base in (901,902):
        if time.monotonic()-start>=600: raise TimeoutError('Inference limit reached; partial file preserved')
        seed=seed_base*100+i
        prompt=question if condition=='plain' else ('## Task\nAnswer the question accurately.\n\n## Question\n'+question+'\n\n## Answer format\nStart with yes or no, followed by a brief explanation.')
        inputs=tokenizer.apply_chat_template([{'role':'user','content':prompt}],tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors='pt')
        torch.manual_seed(seed)
        with torch.inference_mode(): out=model.generate(**inputs,max_new_tokens=150,temperature=.2,top_p=.9,do_sample=True)
        tokens=out[0,inputs['input_ids'].shape[1]:]; raw=tokenizer.decode(tokens,skip_special_tokens=True)
        records.append(dict(condition=condition,case=i,question=question,prompt=prompt,target=target,seed=seed,raw=raw,parsed=parse(raw),input_tokens=inputs['input_ids'].numel(),generated_tokens=tokens.numel()))
        PART.write_text(json.dumps(records,indent=2),encoding='utf8')
        print(condition,i,seed,repr(raw),flush=True)
    result=dict(model='HuggingFaceTB/SmolLM2-135M-Instruct',revision='12fd25f77366fa6b3b4b768ec3050bf629380bac',weights_sha256=digest,parameters=count,torch=torch.__version__,transformers=transformers.__version__,seconds=time.monotonic()-start,settings=dict(temperature=.2,top_p=.9,do_sample=True,max_new_tokens=150,attention_mask=True,assistant_prompt=True),records=records)
    OUT.write_text(json.dumps(result,indent=2),encoding='utf8'); PART.unlink()
if __name__=='__main__':main()
