"""Batched greedy inference and independent, feedback-driven rollouts."""
from time import perf_counter
from genesis04.study import final
from .world import TOOLS,begin,teacher,apply,classify

BATCH=4
TOKENS=64
TURNS=8


def render(tok,chat):
    p=tok.apply_chat_template(chat,tools=TOOLS,enable_thinking=False,add_generation_prompt=True,tokenize=False)
    assert p.rstrip().endswith("</think>")
    return p


def generate(model,tok,prompts,batch_size=BATCH):
    import torch
    if batch_size<1:
        raise ValueError("Invalid batch size")
    model.eval()
    tok.padding_side="left"
    rows=[]
    for off in range(0,len(prompts),batch_size):
        chunk=prompts[off:off+batch_size]
        x=tok(chunk,padding=True,return_tensors="pt",add_special_tokens=False)
        device=next(model.parameters()).device
        x=x.to(device)
        width=x.input_ids.shape[1]
        stops=[tok.eos_token_id,tok.convert_tokens_to_ids("<|endoftext|>")]
        with torch.inference_mode():
            out=model.generate(**x,do_sample=False,max_new_tokens=TOKENS,eos_token_id=stops,
                               pad_token_id=tok.pad_token_id)
        for ids,p,mask in zip(out[:,width:].tolist(),chunk,x.attention_mask,strict=True):
            ids,ended,n=final(ids,False,None,stops)
            rows.append(dict(text=tok.decode(ids),ended=ended,tokens=n,inputs=int(mask.sum()),prompt=p))
    return rows


def predict(model,tok,contexts,batch_size=BATCH):
    rows=generate(model,tok,[render(tok,chat) for s,chat in contexts],batch_size)
    for (s,_),r in zip(contexts,rows,strict=True):
        r["outcome"]=classify(s,r["text"],r["ended"])
    return rows


def probe(model,tok,js):
    start=perf_counter()
    return dict(rows=predict(model,tok,[begin(j) for j in js]),seconds=perf_counter()-start)


def probe_score(js,record):
    from collections import Counter
    counts=Counter()
    by={}
    for job,row in zip(js,record["rows"],strict=True):
        s,_=begin(job)
        outcome=classify(s,row["text"],row["ended"])
        assert outcome==row["outcome"] and 0<row["tokens"]<=TOKENS
        counts[outcome]+=1
        by.setdefault(job.scenario,Counter())[outcome]+=1
    return dict(correct=counts["correct"],premature=counts["premature"],extra=counts["extra"],
                redundant=counts["redundant"],wrong=counts["wrong"],invalid=counts["invalid"],
                by_scenario={k:dict(v) for k,v in by.items()},calls=len(js),
                inputs=sum(r["inputs"] for r in record["rows"]),tokens=sum(r["tokens"] for r in record["rows"]),
                seconds=record["seconds"])


def rollouts(model,tok,js,batch_size=BATCH):
    contexts=[begin(j) for j in js]
    rows=[[] for _ in js]
    active=list(range(len(js)))
    for _ in range(TURNS):
        if not active:
            break
        predictions=predict(model,tok,[contexts[i] for i in active],batch_size)
        pending=[]
        for i,row in zip(active,predictions,strict=True):
            s,chat=contexts[i]
            rows[i].append(row)
            s,_=apply(s,chat,row["text"],row["ended"])
            contexts[i]=(s,chat)
            if not s.ended:
                pending.append(i)
        active=pending
    return [dict(rows=rs,completed=s.placed and s.ended and rs[-1]["outcome"]=="correct",
                 premature=rs[-1]["outcome"]=="premature")
            for (s,_),rs in zip(contexts,rows,strict=True)]


def corrections(job,trace):
    s,chat=begin(job)
    examples=[]
    for row in trace["rows"]:
        assert classify(s,row["text"],row["ended"])==row["outcome"]
        examples.append(dict(prompt_chat=chat.copy(),answer=teacher(s),outcome=row["outcome"]))
        s,_=apply(s,chat,row["text"],row["ended"])
        if s.ended:
            break
    return examples


def rollout_score(job,trace):
    s,chat=begin(job)
    assert 1<=len(trace["rows"])<=TURNS
    for row in trace["rows"]:
        assert not s.ended
        assert classify(s,row["text"],row["ended"])==row["outcome"]
        s,_=apply(s,chat,row["text"],row["ended"])
    assert s.ended or len(trace["rows"])==TURNS
    assert trace["completed"]==(s.placed and s.ended and trace["rows"][-1]["outcome"]=="correct")
    assert trace["premature"]==(trace["rows"][-1]["outcome"]=="premature")
    return dict(completed=trace["completed"],premature=trace["premature"],calls=len(trace["rows"]),
                inputs=sum(x["inputs"] for x in trace["rows"]),tokens=sum(x["tokens"] for x in trace["rows"]))
