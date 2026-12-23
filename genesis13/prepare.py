from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis11.model import PARENT
from genesis04.prepare import check,MODEL
from genesis12.prepare import tokenizer
from .model import BASE,SHA,SEED
from .world import jobs,begin,teacher,call,apply,TOOLS
from .interaction import render
from .retention import retention

REVIEW=Path("research/GENESIS-13-prompts.json")


def review_cases(tok):
    rows={}
    for i,j in enumerate(jobs("dev")):
        s,chat=begin(j)
        for turn in range(5):
            p=render(tok,chat)
            answer=teacher(s)
            prefix=tok.encode(p,add_special_tokens=False)
            ids=tok.encode(p+answer+"<|im_end|>",add_special_tokens=False)
            assert ids[:len(prefix)]==prefix
            rows[f"{i}-{turn}"]=dict(user=chat[1]["content"],messages=chat.copy(),tools=TOOLS,
                                    rendered=p,reference_response=answer)
            s,_=apply(s,chat,answer,True)
            if s.ended:
                break
    from genesis12.world import initial as old_initial,desired as old_desired
    from genesis12.interaction import render as old_render
    for i,c in enumerate(retention("dev")):
        chat,event=old_initial(c)
        rows[f"ret-{i}"]=dict(user=c.user,messages=chat,rendered=old_render(tok,chat,c),
                              reference_response=old_desired(c,event))
    return rows


def meta():
    assert digest(BASE)==SHA==read(Path("research/GENESIS-12-choices.json"))["hashes"]["language-2.pt"]
    parent=digest(PARENT)
    assert parent==read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    candidate=check()["candidate"]
    assert candidate==read(Path("research/GENESIS-04-choices.json"))["candidate"]
    expected=review_cases(tokenizer())
    review=read(REVIEW)["families"]
    assert expected.keys()==review.keys()
    for k,row in expected.items():
        assert all(review[k][f]==v for f,v in row.items())
    pilot=read(Path("runs/GENESIS-13-pilot/pilot.json"))
    train=47*pilot["train_seconds"]*2
    infer=260*pilot["inference_seconds"]
    estimate=dict(training_seconds=train,inference_seconds=infer,other_seconds=600,
                  pilot_seconds=90,total_seconds=train+infer+690,checkpoint_bytes=96_000_000)
    assert estimate["total_seconds"]<5400
    return dict(base=SHA,parent=parent,candidate=candidate,seed=SEED,review=digest(REVIEW),
                pilot=digest(Path("runs/GENESIS-13-pilot/pilot.json")),estimate=estimate)


if __name__=="__main__":
    save(Path(sys.argv[1])/"meta.json",meta())
