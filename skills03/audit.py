from pathlib import Path
import sys
from autoresearch.runner import read,digest
from . import dev,held
from .prepare import checkpoint,roster
from .score import compute,material
from .tasks import trial

root=Path(sys.argv[1])
choices=read(Path("research/MC-03-choices.json"))
assert choices["roster"]==roster()
for name,sha in choices["development"].items():
    assert digest(root/name)==sha
questions = [x[0] for m in (dev,held) for group in (m.ROUTES,m.MATH,m.MIX) for x in group]
assert len(questions)==len(set(questions))
data=read(Path(sys.argv[2]))
assert data==compute(root)
isolated=read(root/"test-isolated.json")
for key,skills in data.items():
    checkpoint(key,choices["roster"][key])
    for skill,raw in skills.items():
        if skill!="combined":
            assert isolated[key+"-"+skill]==raw["counts"]
        for r,item in zip(raw["rows"],material(held,skill),strict=True):
            turns=iter(r["turns"])
            def generate(prompt,mode):
                t=next(turns)
                assert t["mode"]==mode and t["prompt"]==prompt
                assert t["generated_tokens"]==len(t["ids"])<=24 and t["input_tokens"]<=512
                return {k:v for k,v in t.items() if k not in ("prompt","mode")}
            reference=item[1] if skill in ("arguments","observation","hidden") else ""
            assert trial(generate,item[0],skill,reference)=={k:v for k,v in r.items() if k!="scores"}
            assert next(turns,None) is None
            if skill=="combined":
                assert 2<=len(r["turns"])<=4
            else:
                assert len(r["turns"])==1
