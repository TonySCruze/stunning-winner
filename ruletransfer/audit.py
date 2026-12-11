import sys
from pathlib import Path
from autoresearch.runner import read, digest
from naturalstudy.prepare import fingerprints
from sequence5.study import torch
from sequence5.audit import tensor_hash
from .design import WORLDS, ARMS, probes, training, TRAINABLE

def audit(root, phase, records):
    expected = {(w,a,s) for w in WORLDS[phase] for a in ARMS for s in ([0] if a=="frozen" else [1,2])}
    indexed = {(r["world"],r["arm"],r["stage"]):r for r in records}
    assert set(indexed)==expected and len(records)==len(expected)
    assert len({r["frozen"] for r in records})==1
    for (world,arm,stage), r in indexed.items():
        assert [(x["kind"],x["question"],x["answer"]) for x in r["outcomes"]]==list(probes(world))
        if stage:
            parent = indexed[world,arm,1] if stage==2 else indexed[world,"frozen",0]
            ck=torch.load(root/f"{phase}-{world}-{arm}-{stage}.pt", weights_only=True)
            assert r["before"]==ck["before"]==parent["after"]
            assert r["after"]==ck["after"]==tensor_hash(ck["layer"])
            assert sum(t.numel() for t in ck["layer"].values())==TRAINABLE
            assert ck["history"]==list(training(world,arm,stage))
            assert ck["tokens"]==r["training_tokens"]>0
        else:
            assert r["before"]==r["after"] and r["training_tokens"]==0

if __name__ == "__main__":
    root=Path(sys.argv[1])
    assert fingerprints()==read(root/"reference.json")
    evidence=read(Path(sys.argv[2]))
    for phase, records in evidence.items():
        assert records==read(root/f"{phase}.json")
        audit(root,phase,records)
