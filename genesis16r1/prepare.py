from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis04.prepare import check
from genesis12.prepare import tokenizer
from .model import SHA,parent_record
from .world import jobs,snapshots,teacher,tools
from .interaction import render,STAGES

REVIEW=Path("research/GENESIS-16R1-prompts.json")


def review_cases(tok):
    rows={}
    for i,j in enumerate(jobs("dev")):
        for stage,(s,chat) in zip(STAGES,snapshots(j),strict=True):
            p=render(tok,s,chat)
            answer=teacher(s)
            prefix=tok.encode(p,add_special_tokens=False)
            ids=tok.encode(p+answer+"<|im_end|>",add_special_tokens=False)
            assert ids[:len(prefix)]==prefix
            rows[f"{j.world}-{i}-{stage}"]=dict(user=chat[1]["content"],messages=chat.copy(),
                tools=tools(j.world),rendered=p,reference_response=answer)
    return rows


def meta():
    parent=parent_record()
    candidate=check()["candidate"]
    assert candidate==read(Path("research/GENESIS-04-choices.json"))["candidate"]
    expected=review_cases(tokenizer())
    review=read(REVIEW)["families"]
    assert expected.keys()==review.keys()
    for k,row in expected.items():
        assert all(review[k][f]==v for f,v in row.items())
    historical=read(Path("research/GENESIS-15-resources.json"))["budget"]["seconds"]
    prior=read(Path("research/GENESIS-16-development-resources.json"))["budget"]["seconds"]
    estimate=dict(historical_seconds=historical,prior_revision_seconds=prior,
                  scaled_seconds=1.5*historical,other_seconds=600,
                  total_seconds=prior+1.5*historical+600)
    assert estimate["total_seconds"]<5400
    return dict(base=SHA,parent=parent,candidate=candidate,review=digest(REVIEW),
                resource_reference=digest(Path("research/GENESIS-15-resources.json")),estimate=estimate)


if __name__=="__main__":
    save(Path(sys.argv[1])/"meta.json",meta())
