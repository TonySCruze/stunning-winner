from pathlib import Path
import math,sys
from autoresearch.runner import read,digest
from .design import conditions,legal,DEV
from .held import TEST
from .prepare import roster,checkpoint
from .score import compute

root=Path(sys.argv[1])
choices=read(Path("research/MC-04-choices.json"))
data=read(Path(sys.argv[2]))
assert data==compute(root) and choices["roster"]==roster()
assert len({x[1] for x in TEST+DEV})==len(TEST)+len(DEV)
for name,sha in choices["development"].items():
    assert digest(root/name)==sha
for key,d in data.items():
    assert d["sha"]==roster()[key]
    checkpoint(key,d["sha"])
    assert d["prompts"]==sum(b["size"] for b in d["batches"])==400
    assert d["vocab"]==read(root/f"dev-{key}.json")["vocab"]
    prompts={}
    for design,r in zip(conditions(TEST),d["rows"],strict=True):
        assert all(r[k]==v for k,v in design.items())
        assert legal(r,d["vocab"])==r["ids"] and len(set(r["ids"]))==4
        idx=min(range(4),key=lambda i:(-r["logits"][i],r["ids"][i]))
        assert idx==r["selected"] and r["token"]==r["labels"][idx]
        raw=[math.exp(x-r["log_normalizer"]) for x in r["logits"]]
        assert math.isclose(sum(raw),r["mass"]) and 0<r["mass"]<=1
        assert all(math.isclose(x/sum(raw),p) for x,p in zip(raw,r["probabilities"]))
        info=(r["input_tokens"],r["log_normalizer"],r["unmasked_top_id"])
        assert prompts.setdefault(r["prompt"],info)==info
    assert len(prompts)==400 and sum(x[0] for x in prompts.values())==d["inputs"]
    assert d["scenario"]["codes"]["groups"]==48
