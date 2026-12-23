from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis19.prepare import meta as original_meta,verify_models

def meta():
    m=original_meta()
    original=read(Path("research/GENESIS-19-prompts.json"))["families"]
    review=read(Path("research/GENESIS-19R2-prompts.json"))["families"]
    assert original==review
    ledger=read(Path("runs/autoresearch/GENESIS-19R1-budget.json"))
    assert 0<ledger["seconds"]<7200
    return dict(**m,prior_seconds=ledger["seconds"],review=digest(Path("research/GENESIS-19R2-prompts.json")),
                adaptation="dynamic int8 frozen linears and final MLP LoRA with native 2B reference")

if __name__=="__main__":
    verify_models()
    save(Path(sys.argv[1])/"meta.json",meta())
