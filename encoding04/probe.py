import math
from time import monotonic
from .design import conditions,legal,vocabulary


def normalize(logits):
    weights=[math.exp(x-max(logits)) for x in logits]
    return [w/sum(weights) for w in weights]


def measure(model,cases):
    import torch
    start=monotonic()
    tok=model.tokenizer
    vocab=vocabulary(tok)
    rows=list(conditions(cases))
    prompts={}
    for r in rows:
        if r["prompt"] not in prompts:
            ids=tok.apply_chat_template([dict(role="user",content=r["prompt"])],
                                        add_generation_prompt=True,tokenize=True)
            assert 0<len(ids)<=256
            prompts[r["prompt"]]=ids
    # Same prompt, same logits for all mask-only comparisons.
    outputs={}
    batches=[]
    keys=sorted(prompts,key=lambda p:len(prompts[p]))
    model.model.eval()
    with torch.inference_mode():
        for i in range(0,len(keys),8):
            batch=keys[i:i+8]
            width=max(len(prompts[p]) for p in batch)
            mask=torch.tensor([[0]*(width-len(prompts[p]))+[1]*len(prompts[p]) for p in batch])
            x=torch.tensor([[tok.eos_token_id]*(width-len(prompts[p]))+prompts[p] for p in batch])
            pos=(mask.cumsum(1)-1).clamp_min(0)
            t=monotonic()
            logits=model.model(input_ids=x,attention_mask=mask,position_ids=pos,
                               use_cache=False,logits_to_keep=1).logits[:,-1,:].double()
            z=torch.logsumexp(logits,dim=1)
            for j,p in enumerate(batch):
                outputs[p]=({v:logits[j,v].item() for v in vocab.values()},z[j].item(),int(logits[j].argmax()))
            batches.append(dict(size=len(batch),width=width,seconds=monotonic()-t))
    for r in rows:
        scores,z,top=outputs[r["prompt"]]
        ids=legal(r,vocab)
        logits=[scores[i] for i in ids]
        probs=normalize(logits)
        best=max(range(4),key=lambda j:(logits[j],-ids[j]))
        r.update(ids=ids,logits=logits,log_normalizer=z,unmasked_top_id=top,
                 mass=sum(math.exp(x-z) for x in logits),probabilities=probs,
                 selected=best,token=r["labels"][best],input_tokens=len(prompts[r["prompt"]]))
    return dict(rows=rows,vocab=vocab,inputs=sum(map(len,prompts.values())),batches=batches,
                prompts=len(prompts),seconds=monotonic()-start)
