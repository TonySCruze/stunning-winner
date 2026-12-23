from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis11.model import PARENT
from genesis04.prepare import check
from genesis12.prepare import tokenizer
from .model import SHA,SEED,parent_record
from .world import jobs,PRACTICE,begin,trajectory,goal
from .engine import guided,render_example
from .retention import anchors,example

REVIEW=Path("research/GENESIS-17-prompts.json")


def review_cases(tok):
    rows={}
    def add(k,e):
        p=render_example(tok,e)
        prefix=tok.encode(p,add_special_tokens=False)
        ids=tok.encode(p+e["answer"]+"<|im_end|>",add_special_tokens=False)
        assert ids[:len(prefix)]==prefix
        rows[k]=dict(user=e["prompt_chat"][1]["content"],messages=e["prompt_chat"],rendered=p,
                     reference_response=e["answer"],world=e["world"])
    for j in jobs("dev"):
        assert j.world in PRACTICE
        steps=trajectory(j)
        add(f"{j.world}-{j.variant}-first",steps[0])
        add(f"{j.world}-{j.variant}-last",steps[-1])
        c,a=goal(j)
        add(f"{j.world}-{j.variant}-goal",dict(prompt_chat=c,answer=a,world="goal"))
    for i,j in enumerate(anchors("dev")):
        add(f"retention-{i}",example(j))
    return rows


def meta():
    parent=parent_record()
    assert digest(PARENT)==parent
    candidate=check()["candidate"]
    assert candidate==read(Path("research/GENESIS-04-choices.json"))["candidate"]
    expected=review_cases(tokenizer())
    review=read(REVIEW)["families"]
    assert expected.keys()==review.keys()
    for k,row in expected.items():
        assert all(review[k][f]==v for f,v in row.items())
    historic=read(Path("research/GENESIS-15-resources.json"))["budget"]["seconds"]
    estimate=dict(historical_seconds=historic,scaled_seconds=1.7*historic,other_seconds=600,
                  total_seconds=1.7*historic+600,checkpoint_bytes=96_000_000)
    assert estimate["total_seconds"]<5400
    return dict(base=SHA,parent=parent,candidate=candidate,seed=SEED,review=digest(REVIEW),
                resource_reference=digest(Path("research/GENESIS-15-resources.json")),estimate=estimate)


if __name__=="__main__":
    save(Path(sys.argv[1])/"meta.json",meta())
