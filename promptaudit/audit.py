from pathlib import Path
import math,sys
from autoresearch.runner import read,digest
from .score import compute
from .prepare import roster,checkpoint
from .design import DEV,DEV_OBS,operation_prompts,obs_prompts
from .held import TEST,OBS

root=Path(sys.argv[1])
choices=read(Path("research/PA-01-choices.json"))
data=read(Path(sys.argv[2]))
assert data==compute(root) and choices["roster"]==roster()
assert len(set(q for _,q,_ in DEV+TEST))==len(DEV+TEST)
for p,h in choices["dev"].items():
    assert digest(root/p)==h
for k,d in data.items():
    assert d["sha"]==roster()[k]
    if k!="stock":
        checkpoint(k,d["sha"])
    assert len(d["rows"])==84 and len(d["batch_checks"])==14
    assert d["template"]==data["stock"]["template"]
    seen=set()
    for r,other in zip(d["rows"],data["stock"]["rows"],strict=True):
        kind,i,a=r["kind"],r["index"],r["arm"]
        assert r["input_ids"]==other["input_ids"] and 1<=len(r["ids"])<=16
        assert (kind,i,a) not in seen
        seen.add((kind,i,a))
        if kind=="observation":
            expected=obs_prompts(*OBS[i])[a]
        else:
            assert TEST[i][0]==kind
            expected=operation_prompts(TEST[i][1],i)[a]
            for mode in ("bare","spaced","names","nouns"):
                m=r[mode]
                assert math.isclose(sum(m["probs"]),1) and 0<m["mass"]<=1
                assert m["choice"]==m["probs"].index(max(m["probs"]))
        assert expected==(r["prompt"],r["prefix"])
