from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis11.model import PARENT
from genesis04.prepare import check
from genesis12.prepare import tokenizer
from .model import BASE,SHA,SEED
from .world import jobs,begin,teacher,apply,TOOLS
from .interaction import render
from .retention import retention,old13

REVIEW=Path("research/GENESIS-14-prompts.json")


def review_cases(tok):
    rows={}
    for i,j in enumerate(jobs("dev")):
        s,chat=begin(j)
        for turn in range(6):
            p=render(tok,chat)
            answer=teacher(s)
            prefix=tok.encode(p,add_special_tokens=False)
            ids=tok.encode(p+answer+"<|im_end|>",add_special_tokens=False)
            assert ids[:len(prefix)]==prefix
            rows[f"goal-{i}-{turn}"]=dict(user=chat[1]["content"],messages=chat.copy(),tools=TOOLS,
                                         rendered=p,reference_response=answer)
            s,_=apply(s,chat,answer,True)
            if s.ended:
                break
    for i,j in enumerate(old13("dev")):
        s,chat=begin(j)
        rows[f"ret13-{i}"]=dict(user=chat[1]["content"],messages=chat.copy(),tools=TOOLS,
                               rendered=render(tok,chat),reference_response=teacher(s))
    from genesis12.world import initial,desired,schema
    from genesis12.interaction import render as old_render
    for i,c in enumerate(retention("dev")):
        chat,event=initial(c)
        rows[f"ret12-{i}"]=dict(user=c.user,messages=chat,tools=schema(c),rendered=old_render(tok,chat,c),
                               reference_response=desired(c,event))
    return rows


def meta():
    baseline=read(Path("research/research-baseline.json"))
    assert baseline["study"]=="GENESIS-13" and baseline["checkpoint"]==BASE.as_posix()
    assert digest(BASE)==SHA==baseline["sha256"]==read(Path("research/GENESIS-13-choices.json"))["hashes"][BASE.name]
    parent=digest(PARENT)
    assert parent==baseline["inherited_mlp_sha256"]==read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    candidate=check()["candidate"]
    assert candidate==read(Path("research/GENESIS-04-choices.json"))["candidate"]
    expected=review_cases(tokenizer())
    review=read(REVIEW)["families"]
    assert expected.keys()==review.keys()
    for k,row in expected.items():
        assert all(review[k][f]==v for f,v in row.items())
    historical=read(Path("research/GENESIS-13-resources.json"))["budget"]["seconds"]
    estimate=dict(historical_seconds=historical,scaled_seconds=2*historical,other_seconds=600,
                  total_seconds=2*historical+600,checkpoint_bytes=96_000_000)
    assert estimate["total_seconds"]<5400
    return dict(base=SHA,parent=parent,candidate=candidate,seed=SEED,review=digest(REVIEW),
                resource_reference=digest(Path("research/GENESIS-13-resources.json")),estimate=estimate)


if __name__=="__main__":
    save(Path(sys.argv[1])/"meta.json",meta())
