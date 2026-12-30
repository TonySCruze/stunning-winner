import json, random, shutil, sys
from pathlib import Path
import torch
from autoresearch.runner import read, save, committed, digest
from naturalstudy.study import state_hash
from naturalstudy.config import MODEL
from naturalstudy.prepare import fingerprints
from .data import cases, credit

def answer(model,tok,history,question,seed):
    messages = history + [dict(role='user',content=question)]
    inputs = tok.apply_chat_template(messages,add_generation_prompt=True,return_dict=True,return_tensors='pt')
    torch.manual_seed(seed)
    model.eval()
    with torch.inference_mode():
        output=model.generate(**inputs,do_sample=True,temperature=.2,top_p=.9,max_new_tokens=150)
    prefix=inputs['input_ids'].numel()
    new=output[0,prefix:]
    return dict(text=tok.decode(new,skip_special_tokens=True),input_tokens=prefix,generated_tokens=new.numel())

def lesson(row):
    return [dict(role='user',content=row[0]),dict(role='assistant',content=row[1])]

def run(root,phase):
 sys.path.insert(0,str(Path('local_deps').resolve()))
 from transformers import AutoTokenizer, AutoModelForCausalLM

    if phase not in ('dev','test'): raise ValueError('No replay authorized')
    if phase=='test':
        choice=Path('research/LM-N02-choices.json')
        committed(choice)
        assert digest(choice)==read(root/'development.json')['decisions']
    assert fingerprints()==read(root/'reference.json')
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    rows,controls=cases(phase)
    seed=780 if phase=='dev' else 980
    tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
    questions=[r[2:] for r in rows]+controls
    records=[]
    for arm in ('combined','continued'):
        model=AutoModelForCausalLM.from_pretrained(MODEL,local_files_only=True,dtype=torch.float32)
        model.requires_grad_(False)
        layer=model.model.layers[-1]
        layer.requires_grad_(True)
        assert sum(p.numel() for p in model.parameters())==134515008 and sum(p.numel() for p in layer.parameters())==3540096
        for stage in range(3):
            path=root/f'{phase}-{arm}-{stage}.pt'
            before=state_hash(layer)
            history=[]
            train_tokens=0
            if stage:
                if path.exists():
                    ck=torch.load(path,weights_only=True)
                    assert ck['before']==before
                    layer.load_state_dict(ck['layer'])
                    assert state_hash(layer)==ck['after']
                    history,train_tokens=ck['history'],ck['tokens']
                else:
                    assert shutil.disk_usage(root).free>1500000000
                    model.train()
                    opt=torch.optim.AdamW(layer.parameters(),lr=1e-5)
                    for pair in range(4):
                        current=2*(stage-1)+pair%2
                        for index in (current,pair%2 if stage==2 and arm=='combined' else current):
                            msgs=lesson(rows[index])
                            prefix=tok.apply_chat_template(msgs[:1],add_generation_prompt=True)
                            ids=tok.apply_chat_template(msgs,return_tensors='pt')
                            assert ids[0,:len(prefix)].tolist()==prefix
                            labels=ids.clone()
                            labels[:,:len(prefix)]=-100
                            opt.zero_grad()
                            loss=model(input_ids=ids,labels=labels).loss
                            loss.backward()
                            torch.nn.utils.clip_grad_norm_(layer.parameters(),1,error_if_nonfinite=True)
                            opt.step()
                            train_tokens+=ids.numel()
                            history.append(index)
                    tmp=path.with_suffix('.tmp')
                    torch.save(dict(before=before,after=state_hash(layer),layer=layer.state_dict(),history=history,tokens=train_tokens),tmp)
                    tmp.replace(path)
            for i,(q,target) in enumerate(questions):
                memory=lesson(rows[i]) if arm=='combined' and i<2*stage else []
                alternatives=[r[3] for r in rows[i//2*2:i//2*2+2]] if i<4 else [target]
                def sample(context):
                    result=answer(model,tok,context,q,seed+i)
                    result['credit']=credit(result['text'],target,alternatives)
                    return result
                bare=sample([])
                aided=sample(memory) if memory else bare
                records.append(dict(arm=arm,stage=stage,i=i,question=q,target=target,seed=seed+i,history=history,training_tokens=train_tokens,after=state_hash(layer) if i==0 else None,bare=bare,system=aided,memory_bytes=len(json.dumps(memory).encode()) if memory else 0))
        del model
    save(root/f'{phase}.json',records)

if __name__=='__main__': run(Path(sys.argv[1]),sys.argv[2])
