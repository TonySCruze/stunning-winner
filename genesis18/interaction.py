"""Batched interaction, observable completion and goal recognition."""
from time import perf_counter
from genesis15.interaction import generate,BATCH,TURNS
from .world import begin,tools,classify,advance,teacher,goal,choice


def render(tok,chat,world):
    ts=tools(world) if world in ("visit","stock","meeting","review") else None
    p=tok.apply_chat_template(chat,tools=ts,enable_thinking=False,add_generation_prompt=True,tokenize=False)
    assert p.rstrip().endswith("</think>")
    return p


def predict(model,tok,contexts):
    rows=generate(model,tok,[render(tok,c,s.job.world) for s,c in contexts])
    for (s,_),r in zip(contexts,rows,strict=True):
        r["outcome"]=classify(s,r["text"],r["ended"])
    return rows


def rollouts(model,tok,js):
    start=perf_counter()
    contexts=[begin(j) for j in js]
    traces=[[] for _ in js]
    active=list(range(len(js)))
    for _ in range(10):
        if not active:
            break
        rows=predict(model,tok,[contexts[i] for i in active])
        pending=[]
        for i,r in zip(active,rows,strict=True):
            s,c=contexts[i]
            traces[i].append(r)
            advance(s,c,r["text"],r["ended"])
            if not s.ended:
                pending.append(i)
        active=pending
    return dict(seconds=perf_counter()-start,rows=[
        dict(rows=rs,completed=s.confirmed and s.ended and rs[-1]["outcome"]=="correct",
             premature=rs[-1]["outcome"]=="premature") for (s,_),rs in zip(contexts,traces,strict=True)])


def rollout_score(job,trace):
    s,c=begin(job)
    assert 1<=len(trace["rows"])<=10
    errors=0
    for r in trace["rows"]:
        assert not s.ended
        outcome=advance(s,c,r["text"],r["ended"])
        assert outcome==r["outcome"] and 0<r["tokens"]<=64
        errors+=outcome in ("wrong","invalid","redundant","extra")
    assert s.ended or len(trace["rows"])==10
    assert trace["completed"]==(s.confirmed and s.ended and trace["rows"][-1]["outcome"]=="correct")
    assert trace["premature"]==(trace["rows"][-1]["outcome"]=="premature")
    return dict(completed=trace["completed"],premature=trace["premature"],errors=errors,
                calls=len(trace["rows"]),tokens=sum(r["tokens"] for r in trace["rows"]))


def corrections(job,trace):
    s,c=begin(job)
    out=[]
    for r in trace["rows"]:
        assert classify(s,r["text"],r["ended"])==r["outcome"]
        out.append(dict(prompt_chat=c.copy(),answer=teacher(s),world=job.world,outcome=r["outcome"]))
        advance(s,c,r["text"],r["ended"])
        if s.ended:
            break
    return out


def goal_probes(model,tok,js):
    start=perf_counter()
    prompts=[render(tok,goal(j)[0],"goal") for j in js]
    rows=generate(model,tok,prompts)
    return dict(rows=rows,seconds=perf_counter()-start)


def goal_score(js,record):
    from collections import Counter
    out={}
    for j,r in zip(js,record["rows"],strict=True):
        assert 0<r["tokens"]<=64
        result="correct" if r["ended"] and choice(r["text"])==goal(j)[1] else "wrong"
        out.setdefault(j.world,Counter())[result]+=1
    return {w:dict(c) for w,c in out.items()}
