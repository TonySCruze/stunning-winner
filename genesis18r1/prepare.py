from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis18.model import BASE,BASE15,SHA,SHA15
from genesis18.choose import choose as original_choose
from genesis18.world import PRACTICE,HOLDOUT
from .world import jobs,anchors

ORIGINAL=Path("runs/GENESIS-18")
CHOICES=Path("research/GENESIS-18-choices.json")
LEDGER=Path("runs/autoresearch/GENESIS-18-budget.json")

def meta():
    assert read(Path("research/GENESIS-18R1-prompts.json"))["families"] == read(
        Path("research/GENESIS-18-prompts.json"))["families"]
    c=read(CHOICES)
    assert c==original_choose(ORIGINAL)
    assert c["selected"] is not None
    assert digest(BASE)==SHA and digest(BASE15)==SHA15
    candidate=ORIGINAL/f'candidate-{c["selected"]}.pt'
    assert digest(candidate)==c["hashes"][candidate.name]
    ledger=read(LEDGER)
    assert 0<ledger["seconds"]<5400
    d=read(ORIGINAL/"dev-evidence.json")
    checks=[b["check"] for b in d["blocks"]]
    slow=max(sum(v["seconds"] for v in r["rollouts"].values()) for r in checks)
    other=max(r["retention"]["seconds"]+r["goals"]["seconds"] for r in checks)
    estimate=ledger["seconds"]+1.1*3*(slow*7/6+other)+60
    assert estimate<5400, f"Estimated cumulative seconds {estimate} exceed budget"
    js=list(jobs())
    assert len(js)==7 and sum(j.world==HOLDOUT for j in js)==4
    return dict(original_choices=digest(CHOICES),original_evidence=c["evidence"],
                candidate=candidate.as_posix(),candidate_sha=digest(candidate),
                parent=SHA,reference=SHA15,prior_seconds=ledger["seconds"],
                estimated_cumulative_seconds=estimate,review=digest(Path("research/GENESIS-18R1-prompts.json")))

if __name__=="__main__":
    save(Path(sys.argv[1])/"meta.json",meta())
