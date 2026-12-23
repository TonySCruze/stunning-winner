from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis04.prepare import check,MODEL
from genesis11.model import PARENT
from .world import cases,initial,desired,schema
from .views import views

REVIEW=Path("research/GENESIS-12-prompts.json")


def tokenizer():
    sys.path.insert(0,str(Path("runs/qwen-deps").resolve()))
    import transformers
    assert transformers.__version__=="5.4.0"
    return transformers.AutoTokenizer.from_pretrained(MODEL,local_files_only=True)


def review_cases(tok):
    rows={}
    for i,c in enumerate(cases("dev")):
        chat,event=initial(c)
        prompt=tok.apply_chat_template(chat,tools=schema(c),enable_thinking=False,
                                      add_generation_prompt=True,tokenize=False)
        answer=desired(c,event)
        prefix=tok.encode(prompt,add_special_tokens=False)
        ids=tok.encode(prompt+answer+"<|im_end|>",add_special_tokens=False)
        assert ids[:len(prefix)]==prefix
        rows[f"{i:02d}"]=dict(user=c.user,reference_response=answer,rendered=prompt,
                              messages=chat,tools=schema(c),views=list(views(c,event)))
    return rows


def meta():
    parent=digest(PARENT)
    assert parent==read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    candidate=check()["candidate"]
    assert candidate==read(Path("research/GENESIS-04-choices.json"))["candidate"]
    review=read(REVIEW)
    expected=review_cases(tokenizer())
    for k,row in expected.items():
        actual=review["families"][k]
        assert all(actual[f]==v for f,v in row.items())
    pilot=read(Path("runs/GENESIS-12-pilot/pilot.json"))
    train=35*sum(x["seconds"] for x in pilot["timings"].values())*2
    estimate=dict(training_seconds=train,other_seconds=2700,pilot_seconds=90,
                  total_seconds=train+2790,checkpoint_bytes=6*3*pilot["parameters"]["trainable"]*4)
    assert estimate["total_seconds"]<5400 and estimate["checkpoint_bytes"]+100_000_000<1_000_000_000
    return dict(parent=parent,candidate=candidate,review=digest(REVIEW),
                pilot=digest(Path("runs/GENESIS-12-pilot/pilot.json")),estimate=estimate)


if __name__=="__main__":
    save(Path(sys.argv[1])/"meta.json",meta())
