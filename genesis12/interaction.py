"""Native tool generation with replayable decisions and short job rollouts."""
from time import perf_counter
from genesis04.study import final
from .world import initial,schema,decision,apply,desired

BATCH=2
TOKENS=64
TURNS=4


def render(tok,chat,c):
    p=tok.apply_chat_template(chat,tools=schema(c),enable_thinking=False,
                              add_generation_prompt=True,tokenize=False)
    assert p.rstrip().endswith("</think>")
    return p


def predict(model,tok,contexts):
    import torch
    model.eval()
    results=[]
    for offset in range(0,len(contexts),BATCH):
        chunk=contexts[offset:offset+BATCH]
        prompts=[render(tok,chat,c) for c,chat,event in chunk]
        tok.padding_side="left"
        x=tok(prompts,padding=True,return_tensors="pt",add_special_tokens=False)
        width=x.input_ids.shape[1]
        stops=[tok.eos_token_id,tok.convert_tokens_to_ids("<|endoftext|>")]
        with torch.inference_mode():
            out=model.generate(**x,do_sample=False,max_new_tokens=TOKENS,
                               eos_token_id=stops,pad_token_id=tok.pad_token_id)
        for (c,chat,event),ids,p,mask in zip(chunk,out[:,width:].tolist(),prompts,x.attention_mask):
            visible,ended,n=final(ids,False,None,stops)
            text=tok.decode(visible)
            results.append(dict(text=text,ended=ended,tokens=n,inputs=int(mask.sum()),
                                outcome=decision(c,event,text,ended),prompt=p))
    return results


def probes(model,tok,cs):
    start=perf_counter()
    contexts=[(c,*initial(c)) for c in cs]
    # initial returns chat and event
    return dict(rows=predict(model,tok,contexts),seconds=perf_counter()-start)


def summarize(cs,record):
    from collections import Counter
    total=Counter()
    by={}
    for c,row in zip(cs,record["rows"],strict=True):
        _,event=initial(c)
        outcome=decision(c,event,row["text"],row["ended"])
        assert outcome==row["outcome"] and 0<row["tokens"]<=TOKENS
        total[outcome]+=1
        by.setdefault(c.kind,Counter())[outcome]+=1
    return dict(correct=total["correct"],premature=total["premature"],extra=total["extra"],
                wrong=total["wrong"],by_kind={k:dict(v) for k,v in by.items()},
                calls=len(cs),inputs=sum(r["inputs"] for r in record["rows"]),
                tokens=sum(r["tokens"] for r in record["rows"]),seconds=record["seconds"])


def rollout(model,tok,c,first):
    chat,event=initial(c)
    rows=[]
    row=first
    for turn in range(TURNS):
        outcome=decision(c,event,row["text"],row["ended"])
        rows.append(dict(**row))
        if row["ended"] and row["text"].strip().lower().rstrip(".!")=="done":
            return dict(rows=rows,completed=event=="placed",premature=event!="placed")
        if event=="placed":
            return dict(rows=rows,completed=False,premature=False)
        event,_=apply(chat,c,row["text"],row["ended"])
        if turn+1<TURNS:
            row=predict(model,tok,[(c,chat,event)])[0]
    return dict(rows=rows,completed=False,premature=False)
