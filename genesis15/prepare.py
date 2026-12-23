from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis11.model import PARENT
from genesis04.prepare import check
from genesis12.prepare import tokenizer
from .model import BASE,SHA,SEED,parent_record
from .world import jobs,begin,teacher,apply,TOOLS
from .interaction import render,BATCH
from .retention import old14,retention12
from genesis14.world import begin as begin14
from genesis12.world import initial,desired,schema
from genesis12.interaction import render as render12

REVIEW=Path("research/GENESIS-15-prompts.json")


def review_cases(tok):
    rows={}
    def add(key,chat,answer,tools,prompt):
        prefix=tok.encode(prompt,add_special_tokens=False)
        ids=tok.encode(prompt+answer+"<|im_end|>",add_special_tokens=False)
        assert ids[:len(prefix)]==prefix
        rows[key]=dict(user=chat[1]["content"],messages=chat.copy(),tools=tools,
                       rendered=prompt,reference_response=answer)
    for i,j in enumerate(jobs("dev")):
        s,chat=begin(j)
        for turn in range(5):
            answer=teacher(s)
            add(f"goal-{i}-{turn}",chat,answer,TOOLS,render(tok,chat))
            s,_=apply(s,chat,answer,True)
            if s.ended:
                break
    for i,j in enumerate(old14("dev")):
        s,chat=begin14(j)
        add(f"ret14-{i}",chat,teacher(s),TOOLS,render(tok,chat))
    for i,c in enumerate(retention12("dev")):
        chat,event=initial(c)
        add(f"ret12-{i}",chat,desired(c,event),schema(c),render12(tok,chat,c))
    return rows


def meta():
    parent=parent_record()["inherited_mlp_sha256"]
    assert digest(PARENT)==parent
    candidate=check()["candidate"]
    assert candidate==read(Path("research/GENESIS-04-choices.json"))["candidate"]
    expected=review_cases(tokenizer())
    review=read(REVIEW)["families"]
    assert expected.keys()==review.keys()
    for k,row in expected.items():
        assert all(review[k][f]==v for f,v in row.items())
    historical=read(Path("research/GENESIS-14-resources.json"))["budget"]["seconds"]
    estimate=dict(historical_seconds=historical,scaled_seconds=1.5*historical,other_seconds=600,
                  total_seconds=1.5*historical+600,checkpoint_bytes=96_000_000)
    assert estimate["total_seconds"]<5400
    return dict(base=SHA,parent=parent,candidate=candidate,seed=SEED,batch=BATCH,review=digest(REVIEW),
                resource_reference=digest(Path("research/GENESIS-14-resources.json")),estimate=estimate)


if __name__=="__main__":
    save(Path(sys.argv[1])/"meta.json",meta())
