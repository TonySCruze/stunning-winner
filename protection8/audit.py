import sys
from pathlib import Path
from autoresearch.runner import read
from sequence5.study import torch
from sequence5.audit import tensor_hash
from .design import ARMS,WORLDS,cases,credit

def audit(root,phase,records):
    assert len(records)==len(WORLDS[phase])*8
    assert {(r["world"],r["arm"]) for r in records}=={(w,a) for w in WORLDS[phase] for a in ("baseline",)+ARMS}
    assert len({r["frozen"] for r in records})==1
    for r in records:
        old,new,controls=cases(phase,r["world"])
        assert len(r["outcomes"])==14
        for i,(result,row) in enumerate(zip(r["outcomes"],old+new+controls)):
            assert result["i"]==i and (result["question"],result["target"])==(row["question"],row["target"])
            alternatives=[v["target"] for v in old[i//2*2:i//2*2+2]] if i<8 else [v["target"] for v in new] if i<10 else [row["target"]]
            assert result["credit"]==credit(result["text"],row["target"],alternatives,instruction=i==10)
        if r["arm"]!="baseline":
            ck=torch.load(root/f"{phase}-{r['world']}-{r['arm']}.pt",weights_only=True)
            parent=next(v for v in records if v["world"]==r["world"] and v["arm"]=="baseline")
            assert ck["parent"]==parent["after"]
            assert tensor_hash(ck["layer"])==ck["after"]==r["after"]
            assert sum(t.numel() for t in ck["layer"].values())==3540096
            assert ck["history"]==r["history"] and len(r["history"])==32
        else:
            ck=torch.load(Path(f"runs/LM-N05/{phase}-w{r['world']}-combined-4.pt"),weights_only=True)
            assert ck["after"]==r["after"]

if __name__=="__main__":
    root=Path(sys.argv[1]); data=read(Path(sys.argv[2]))
    for phase in ("dev","test"): audit(root,phase,data[phase])
