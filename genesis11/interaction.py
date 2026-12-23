"""Batched greedy interaction and reproducible scoring of environment traces."""
from dataclasses import asdict
from time import perf_counter
from .world import prompt, step

MAX_TURNS, MAX_TOKENS, BATCH = 5, 12, 4


def interact(model,tok,states):
    import torch
    from dataclasses import replace
    model.eval()
    current=list(states)
    traces=[[] for _ in states]
    started=perf_counter()
    stops=[tok.eos_token_id, tok.convert_tokens_to_ids("<|endoftext|>")]
    for turn in range(MAX_TURNS):
        active=[i for i,s in enumerate(current) if not s.terminal]
        if not active:
            break
        for offset in range(0,len(active),BATCH):
            idx=active[offset:offset+BATCH]
            prompts=[prompt(current[i]) for i in idx]
            old=tok.padding_side
            tok.padding_side="left"
            try:
                x=tok(prompts,return_tensors="pt",padding=True,add_special_tokens=False)
            finally:
                tok.padding_side=old
            width=x.input_ids.shape[1]
            with torch.inference_mode():
                out=model.generate(**x,do_sample=False,max_new_tokens=MAX_TOKENS,
                                   eos_token_id=stops,pad_token_id=tok.pad_token_id)
            for j,i in enumerate(idx):
                ids=out[j,width:].tolist()
                end=next((k for k,v in enumerate(ids) if v in stops),None)
                used=ids if end is None else ids[:end+1]
                text=tok.decode(used if end is None else used[:-1]).strip()
                current[i],event=step(current[i],text,end is not None)
                traces[i].append(dict(text=text,ended=end is not None,event=event,
                                      inputs=int(x.attention_mask[j].sum()),tokens=len(used)))
    return dict(traces=traces,seconds=perf_counter()-started)


def score(states,record):
    from dataclasses import replace
    result=dict(completed=0,placed=0,premature=0,repeated=0,help=0,actions=0,
                inputs=0,tokens=0,calls=0,truncated=0)
    for start,rows in zip(states,record["traces"],strict=True):
        s=start
        rejected=set()
        assert 1<=len(rows)<=MAX_TURNS
        for row in rows:
            assert not s.terminal and 0<row["tokens"]<=MAX_TOKENS
            assert row["ended"] or row["tokens"]==MAX_TOKENS
            s,event=step(s,row["text"],row["ended"])
            assert event==row["event"]
            if event in ("wrong","invalid"):
                result["repeated"]+=row["text"] in rejected
                rejected.add(row["text"])
            result["placed"]+=event=="placed"
            result["completed"]+=event=="done"
            result["premature"]+=event=="premature"
            result["help"]+=event=="help"
            result["actions"]+=1
            result["calls"]+=1
            result["inputs"]+=row["inputs"]
            result["tokens"]+=row["tokens"]
            result["truncated"]+=not row["ended"]
        assert s.terminal or len(rows)==MAX_TURNS
    result["actions_per_completion"]=(result["actions"]/result["completed"]
                                       if result["completed"] else None)
    result["seconds"]=record["seconds"]
    return result
