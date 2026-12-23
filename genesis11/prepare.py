from pathlib import Path
from autoresearch.runner import read,save,digest
from genesis04.prepare import check
from .model import PARENT,SEED,RANK,ALPHA,DROPOUT,LR
from .world import jobs,prompt,teacher,step
from dataclasses import asdict
import sys

REVIEW=Path("research/GENESIS-11-prompts.json")


def review_cases():
    rows=[]
    for s in jobs("dev"):
        while not s.terminal:
            rows.append(dict(user=prompt(s),reference_response=teacher(s)))
            s,_=step(s,teacher(s))
    return rows


def meta():
    parent=digest(PARENT)
    assert parent==read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    candidate=check()["candidate"]
    assert candidate==read(Path("research/GENESIS-04-choices.json"))["candidate"]
    review=read(REVIEW)
    assert [{k:r[k] for k in ('user','reference_response')} for r in review['families'].values()]==review_cases()
    pilot=Path("runs/GENESIS-11-pilot/pilot.json")
    p=read(pilot)
    # Threefold allowance for longer training sequences, plus 20 minutes for
    # generation, diagnostics, loading and scoring. Runtime is also enforced.
    infer=read(pilot.parent/"inference-eos.json")
    train_seconds=90*(p["timings"]["language"]["seconds"]+p["timings"]["jepa"]["seconds"])*3
    estimate=dict(training_seconds=train_seconds,other_seconds=1800,
                  pilot_reservation_seconds=180,estimated_total_seconds=train_seconds+1980,
                  inference_pilot_seconds=infer["seconds"],
                  estimated_checkpoint_bytes=6*3*p["parameters"]["trainable"]*4,
                  estimated_other_bytes=100_000_000)
    assert estimate["estimated_total_seconds"]<5400
    assert estimate["estimated_checkpoint_bytes"]+estimate["estimated_other_bytes"]<1_000_000_000
    return dict(parent=parent,candidate=candidate,review=digest(REVIEW),pilot=digest(pilot),
                seed=SEED,rank=RANK,alpha=ALPHA,dropout=DROPOUT,lr=LR,estimate=estimate)


if __name__=="__main__":
    save(Path(sys.argv[1])/"meta.json",meta())
