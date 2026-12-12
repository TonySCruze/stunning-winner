from pathlib import Path
import sys
from autoresearch.runner import read
from .choose import choose
from .material import LESSONS,REPLAY,RUN,CONFIG
from .held import CASES
from .prepare import check
from .score import compute
from naturalio.runtime import interact

root=Path(sys.argv[1])
data=read(Path(sys.argv[2]))
choices=read(Path("research/RC-01-choices.json"))
assert data==compute(root) and choose(root)==choices
assert len({item[2] for item in CASES})==20
for k,v in choices.items():
    state=check(k)
    c=state["candidates"][RUN]
    assert data[k]["native"]==c and c["status"] in ("accepted","rejected")
    assert c["costs"]["trainable"]==3540096 and c["costs"]["parameters"]==134515008
    ids=c["request"]["experiences"]+REPLAY
    assert [r["experience"] for r in c["costs"]["history"]]==ids*4
    assert len(ids)==len(LESSONS)+2 and len(set(ids))==len(ids)
    assert all(state["experiences"][x]["verified"] for x in ids)
    seen={e["question"] for e in state["experiences"].values()}|{p["question"] for p in c["probes"]}
    for phase in ("inherited","before","after"):
        record=data[k][phase]
        assert record["sha"]==v[phase]
        for item,row in zip(CASES,record["rows"],strict=True):
            assert item[2] not in seen
            it=iter(row["turns"])
            def replay(messages,enabled,prefix):
                t=next(it)
                assert t["prefix"]==prefix and len(t["ids"])==t["generated_tokens"]<=192
                assert messages==row["messages"][:len(messages)]
                for s in t["masks"]:
                    assert enabled and t["ids"][s["position"]] in s["allowed"]
                return t.copy()
            assert interact(replay,item[2],k.title(),item[1],live=True)=={x:y for x,y in row.items() if x!="score"}
            assert next(it,None) is None
