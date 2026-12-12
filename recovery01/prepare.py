from pathlib import Path
import sys
from autoresearch.runner import read,save
from lineage.store import Store,digest
from .material import SEEDS,LESSONS,REPLAY,RUN


def parents():
    return read(Path("research/MC-01-choices.json"))


def store(k):
    return Store(Path("organisms")/k)


def check(k):
    s=store(k)
    state=s.read()
    anchor=parents()[k]
    assert state["individual"]==anchor["identity"] and state["id"]==anchor["lineage"]
    for sha in (anchor["checkpoint"],anchor["parent"]):
        assert sha in state["generations"]
        s.checkpoint(sha)
    assert all(state["experiences"][i]["verified"] and i in state["accepted_experiences"] for i in REPLAY)
    return state


if __name__=="__main__":
    from lineage.smollm import SmolLM
    from lineage.engine import Lineage
    from naturalio.runtime import generator,interact
    from organism_gallery.core import Gallery
    root=Path(sys.argv[1])
    m=SmolLM()
    assert sum(p.numel() for p in m.layer.parameters())==3540096
    review=read(Path("research/RC-01-prompts.json"))
    assert {f"lesson-{i}":r[4] for i,r in enumerate(LESSONS)}=={
        k:v["user"] for k,v in review["families"].items()}
    for k in SEEDS:
        s=store(k)
        state=check(k)
        baseline=root/(k+"-before.json")
        if not baseline.exists():
            assert state["active"]==parents()[k]["checkpoint"] and RUN not in state["candidates"]
            assert m.signature==state["backend"]
            backup=Path("organisms/backups")/(k+"-MC-01.zip")
            Gallery.verify_bundle(backup)
            save(baseline,state)
        pilot=root/(k+"-pilot.json")
        if not pilot.exists():
            m.validate(s.checkpoint(parents()[k]["checkpoint"]))
            trace=interact(generator(m),LESSONS[0][4],k.title(),True,live=True)
            save(pilot,trace)
        assert all(t["seconds"]<45 for t in read(pilot)["turns"])
        print(k,digest(baseline),flush=True)
