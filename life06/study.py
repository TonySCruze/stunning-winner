import sys,time
from pathlib import Path
from autoresearch.runner import read,save
from .prepare import paths
from .tasks import cases


def batch(m,group):
    from lineage.smollm import torch
    tok=m.tokenizer
    ids=[tok.apply_chat_template(c['messages'],add_generation_prompt=True) for c in group]
    width=max(map(len,ids))
    eos=tok.eos_token_id
    x=torch.tensor([[eos]*(width-len(r))+r for r in ids])
    mask=torch.tensor([[0]*(width-len(r))+[1]*len(r) for r in ids])
    start=time.monotonic()
    with torch.inference_mode():
        out=m.model.generate(input_ids=x,attention_mask=mask,pad_token_id=eos,do_sample=False,
                             max_new_tokens=96)[:,width:].tolist()
    result=[]
    for prompt,r in zip(ids,out):
        if eos in r:
            r=r[:r.index(eos)+1]
        result.append(dict(input_tokens=len(prompt),generated_tokens=len(r),ids=r,
                           text=tok.decode(r,skip_special_tokens=True),capped=r[-1]!=eos,prefix='',masks=[]))
    return result,time.monotonic()-start


def run(root,split):
    from lineage.smollm import SmolLM
    from naturalstudy.study import state_hash
    m=SmolLM()
    m.model.eval()
    tasks=list(cases(split))
    for key,path in paths().items():
        file=root/f'{split}-{key}.json'
        if file.exists():
            continue
        if path:
            m.validate(path)
        else:
            m.layer.load_state_dict(m.original)
        turns=[]
        seconds=0
        for start in range(0,len(tasks),6):
            chunk,duration=batch(m,tasks[start:start+6])
            turns.extend(chunk)
            seconds+=duration
        save(file,dict(turns=turns,seconds=seconds,layer=state_hash(m.layer),fixed=m.fixed,
                       parent=path.name if path else 'original',signature=m.signature['reference']))
        print(key,flush=True)


if __name__=='__main__':
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=='verify':
        from .score import score
        score(root)
    else:
        run(root,phase)
