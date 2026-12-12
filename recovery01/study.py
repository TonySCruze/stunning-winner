import random
import sys
from pathlib import Path
from autoresearch.runner import read,save
from lineage.engine import Lineage,Policy
from lineage.smollm import SmolLM,torch
from naturalio.runtime import context,generator,interact
from .prepare import parents,store,check
from .material import LESSONS,REPLAY,CONFIG,SEEDS,RUN


class TrainingContext:
    """Prepend recorded system messages only to the native trainer's user turns."""
    def __init__(self,tok,systems):
        self.tok=tok
        self.systems=systems

    def apply_chat_template(self,messages,**kwargs):
        system=self.systems.get(messages[0]["content"])
        if system:
            messages=[dict(role="system",content=system),*messages]
        return self.tok.apply_chat_template(messages,**kwargs)


class Recovery(SmolLM):
    def train(self,parent,experiences,config,work):
        tok=self.tokenizer
        self.tokenizer=TrainingContext(tok,self.systems)
        try:
            return super().train(parent,experiences,config,work)
        finally:
            self.tokenizer=tok


def develop(m,k):
    state=check(k)
    parent=parents()[k]["checkpoint"]
    assert state["active"]==parent or RUN in state["candidates"]
    line=Lineage(store(k).root,m)
    m.systems={}
    ids=[]
    for i,(family,enabled,q,target,dev,expected) in enumerate(LESSONS):
        system=None if enabled is None else context(k.title(),enabled,live=True)
        m.systems[q]=system
        identity=f"rc01-{i}"
        ids.append(identity)
        line.remember(dict(id=identity,source="RC-01 verified correction",verified=True,
            question=q,answer=target,training_system=system,family=family,
            probe=dict(question=dev,expected=[expected])))
    seed=SEEDS[k]
    random.Random(seed).shuffle(ids)
    torch.manual_seed(seed)
    c=line.cycle(RUN,ids,Policy(),CONFIG,rehearsal_ids=REPLAY,expected_parent=parent)
    if "evaluation" not in c:
        raise RuntimeError(c.get("error","Missing evaluation"))
    print(k,c["status"],flush=True)


def test(m,root):
    from .held import CASES
    choices=read(Path("research/RC-01-choices.json"))
    for k,v in choices.items():
        c=check(k)["candidates"][RUN]
        if c["status"] not in ("accepted","rejected"):
            raise ValueError("Finish native review before test")
        native=root/f"{k}-native.json"
        if not native.exists():
            save(native,c)
        assert read(native)==c
        for phase in ("inherited","before","after"):
            target=root/f"{k}-{phase}-test.json"
            sha=v[phase]
            if not target.exists():
                m.validate(store(k).checkpoint(sha))
                generate=generator(m)
                rows=[interact(generate,q,k.title(),enabled,live=True) for _,enabled,q,_ in CASES]
                save(target,dict(sha=sha,rows=rows))
            assert read(target)["sha"]==sha
            print(k,phase,flush=True)


if __name__=="__main__":
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=="dev":
        m=Recovery()
        for k in SEEDS:
            develop(m,k)
    elif phase=="test":
        test(SmolLM(),root)
    else:
        raise ValueError("No retraining during archive verification")
