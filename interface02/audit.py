from pathlib import Path
import sys
from autoresearch.runner import read,digest
from .actions import interact
from .held import TEST
from .prepare import checkpoint
from .study import DEV
from .score import compute

root = Path(sys.argv[1])
choices = read(Path("research/MC-02-choices.json"))
data = read(Path(sys.argv[2]))
assert data==compute(root)
assert len({r[1] for r in TEST}-set(DEV))==12
for name,sha in choices["development"].items():
    assert digest(root/name)==sha
for k,sha in choices["roster"].items():
    checkpoint(k,sha)
    for arm in choices["arms"]:
        d = data[k][arm]
        assert d["sha"]==sha
        for item,row in zip(TEST,d["rows"],strict=True):
            assert row["question"]==item[1]
            turns = iter(row["turns"])
            def generate(prompt,mode):
                turn = next(turns)
                assert turn["prompt"]==prompt and turn["mode"]==mode
                assert len(turn["ids"])==turn["generated_tokens"]<=24
                return {x:turn[x] for x in ("text","ids","input_tokens","generated_tokens","seconds","capped")}
            replay = interact(arm,item[1],generate)
            assert replay=={x:y for x,y in row.items() if x not in ("question","metrics")}
            assert next(turns,None) is None
    for a,b in zip(data[k]["A"]["rows"],data[k]["B"]["rows"],strict=True):
        assert a["turns"][0]["ids"]==b["turns"][0]["ids"]
