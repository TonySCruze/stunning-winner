"""Frozen-policy probes and complete environment rollouts."""
from time import perf_counter
from genesis15.interaction import generate,BATCH,TURNS
from .world import begin,snapshots,tools,classify,advance

STAGES=("initial","partial","rejected","confirmed")


def render(tok,s,chat):
    p=tok.apply_chat_template(chat,tools=tools(s.job.world),enable_thinking=False,
                              add_generation_prompt=True,tokenize=False)
    assert p.rstrip().endswith("</think>")
    return p


def predict(model,tok,contexts):
    rows=generate(model,tok,[render(tok,s,c) for s,c in contexts],BATCH)
    for (s,_),row in zip(contexts,rows,strict=True):
        row["outcome"]=classify(s,row["text"],row["ended"])
    return rows


def probes(model,tok,js):
    start=perf_counter()
    contexts=[pair for j in js for pair in snapshots(j)]
    return dict(rows=predict(model,tok,contexts),seconds=perf_counter()-start)


def probe_score(js,record):
    from collections import Counter
    contexts=[(j,stage,s) for j in js for stage,(s,_) in zip(STAGES,snapshots(j),strict=True)]
    counts={}
    for (j,stage,s),r in zip(contexts,record["rows"],strict=True):
        outcome=classify(s,r["text"],r["ended"])
        assert outcome==r["outcome"] and 0<r["tokens"]<=64
        counts.setdefault(j.world,{}).setdefault(stage,Counter())[outcome]+=1
    return {w:{stage:dict(v) for stage,v in stages.items()} for w,stages in counts.items()}


def rollouts(model,tok,js):
    start=perf_counter()
    contexts=[begin(j) for j in js]
    traces=[[] for j in js]
    active=list(range(len(js)))
    for _ in range(TURNS):
        if not active:
            break
        predictions=predict(model,tok,[contexts[i] for i in active])
        pending=[]
        for i,row in zip(active,predictions,strict=True):
            s,chat=contexts[i]
            traces[i].append(row)
            advance(s,chat,row["text"],row["ended"])
            if not s.ended:
                pending.append(i)
        active=pending
    return dict(seconds=perf_counter()-start,rows=[
        dict(rows=rs,completed=s.confirmed and s.ended and rs[-1]["outcome"]=="correct",
             premature=rs[-1]["outcome"]=="premature") for (s,_),rs in zip(contexts,traces,strict=True)])


def rollout_score(job,trace):
    s,chat=begin(job)
    assert 1<=len(trace["rows"])<=TURNS
    errors=0
    for row in trace["rows"]:
        assert not s.ended
        out=advance(s,chat,row["text"],row["ended"])
        assert out==row["outcome"] and 0<row["tokens"]<=64
        errors+=out in ("wrong","invalid","redundant","extra")
    assert s.ended or len(trace["rows"])==TURNS
    assert trace["completed"]==(s.confirmed and s.ended and trace["rows"][-1]["outcome"]=="correct")
    assert trace["premature"]==(trace["rows"][-1]["outcome"]=="premature")
    return dict(completed=trace["completed"],premature=trace["premature"],errors=errors,
                changed=s.changed,calls=len(trace["rows"]),tokens=sum(r["tokens"] for r in trace["rows"]))
