from .config import *
import time,psutil
from lineage.scoring import validate_response_mode

def generation(backend,checkpoint,rows):
    from lineage.smollm import torch
    backend.validate(checkpoint);backend.model.eval()
    result={}
    with torch.inference_mode():
        for row in rows:
            q=prompted(row["question"]);validate_response_mode(dict(question=q))
            start=time.perf_counter()
            ids=backend.tokenizer.apply_chat_template([dict(role="user",content=q)],add_generation_prompt=True,return_tensors="pt")
            assert ids.numel()<=512
            output=backend.model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),do_sample=False,max_new_tokens=160)[0,ids.numel():]
            result[row["id"]]=dict(task=row,question=q,assembled=backend.tokenizer.decode(ids[0]),text=backend.tokenizer.decode(output,skip_special_tokens=True),input_tokens=ids.numel(),generated_tokens=len(output),capped=output[-1].item()!=backend.model.generation_config.eos_token_id,seconds=time.perf_counter()-start)
    return result

def review(root,name,rows):
    path=root/(name+"-review.json")
    print("Awaiting recorded review: "+name,flush=True)
    while not path.exists():time.sleep(1)
    labels=read(path)
    assert set(labels)==set(rows)
    for k,v in labels.items():
        assert type(v["content"]) is bool and type(v["presentation"]) is int and 0<=v["presentation"]<=2 and v["reason"]
    return labels

def verdict(before,after,ids):
    gains=[k for k in ids if k in ("D0","D1","D2","D3","T0","T1","T2","T3") and after[k]["content"] and after[k]["presentation"]>before[k]["presentation"]]
    losses=[k for k in ids if before[k]["content"] and not after[k]["content"]]
    regressions=[k for k in ids if after[k]["presentation"]<before[k]["presentation"]]
    return dict(accepted=len(gains)>=2 and not losses and not regressions,gains=gains,losses=losses,regressions=regressions)
