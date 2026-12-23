from time import perf_counter
from genesis04.study import final
from .world import TOOLS,begin,teacher,apply,classify
from genesis12.interaction import TOKENS,BATCH

TURNS=8


def render(tok,chat):
    p=tok.apply_chat_template(chat,tools=TOOLS,enable_thinking=False,add_generation_prompt=True,tokenize=False)
    assert p.rstrip().endswith("</think>")
    return p


def predict(model,tok,contexts):
    import torch
    model.eval()
    rows=[]
    tok.padding_side="left"
    for off in range(0,len(contexts),BATCH):
        chunk=contexts[off:off+BATCH]
        prompts=[render(tok,chat) for s,chat in chunk]
        x=tok(prompts,padding=True,return_tensors="pt",add_special_tokens=False)
        width=x.input_ids.shape[1]
        stops=[tok.eos_token_id,tok.convert_tokens_to_ids("<|endoftext|>")]
        with torch.inference_mode():
            out=model.generate(**x,do_sample=False,max_new_tokens=TOKENS,eos_token_id=stops,
                               pad_token_id=tok.pad_token_id)
        for (s,_),ids,p,mask in zip(chunk,out[:,width:].tolist(),prompts,x.attention_mask):
            ids,ended,n=final(ids,False,None,stops)
            text=tok.decode(ids)
            rows.append(dict(text=text,ended=ended,tokens=n,inputs=int(mask.sum()),prompt=p,
                             outcome=classify(s,text,ended)))
    return rows


def probe(model,tok,js):
    start=perf_counter()
    contexts=[begin(j) for j in js]
    return dict(rows=predict(model,tok,contexts),seconds=perf_counter()-start)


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


def rollout(model,tok,job):
    s,chat=begin(job)
    rows=[]
    for _ in range(TURNS):
        before=dict(s=s,chat=chat.copy())
        row=predict(model,tok,[(s,chat)])[0]
        rows.append(row)
        s,event=apply(s,chat,row["text"],row["ended"])
        if s.ended:
            break
    return dict(rows=rows,completed=s.placed and s.ended and rows[-1]["outcome"]=="correct",
                premature=rows[-1]["outcome"]=="premature")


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
