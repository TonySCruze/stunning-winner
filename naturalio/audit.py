from pathlib import Path
import sys
from autoresearch.runner import read,digest
from .score import compute
from .prepare import reviewed,roster,checkpoint
from .development import FAMILIES
from .held import QUESTIONS
from .runtime import interact,LIMIT

root=Path(sys.argv[1])
reviewed()
assert set(FAMILIES)==set(QUESTIONS) and not set(FAMILIES.values())&set(QUESTIONS.values())
choices=read(Path("research/PA-02-choices.json"))
data=read(Path(sys.argv[2]))
assert choices["roster"]==roster() and data==compute(root)
for filename,sha in choices["files"].items():
    assert digest(root/filename)==sha
for k,d in data.items():
    assert d["sha"]==roster()[k]
    if k!="stock":
        checkpoint(k,d["sha"])
    assert set(d["rows"])==set(QUESTIONS)|{"optional"}
    for family,r in d["rows"].items():
        turns=iter(r["turns"])
        def replay(messages,enabled,prefix):
            assert messages==r["messages"][:len(messages)]
            t=next(turns)
            assert t["prefix"]==prefix and len(t["ids"])==t["generated_tokens"]<=LIMIT
            for mask in t["masks"]:
                assert enabled and t["ids"][mask["position"]] in mask["allowed"]
            return t.copy()
        q=QUESTIONS["tool" if family=="optional" else family]
        assert interact(replay,q,"Evo",True,family=="tool")==r
        assert next(turns,None) is None
