from pathlib import Path
from autoresearch.runner import read,digest
from genesis11.model import load,attach,restore,adapter,LR

BASE=Path("runs/GENESIS-17/candidate-2.pt")
SHA="b5d18d9924865b3fad918ba0f56ea798c2fde3a2abe035e1a7d0c9d0bdc366d7"
BASE15=Path("runs/GENESIS-15/candidate-2.pt")
SHA15="b1d30f24164e92e58e6f22b76267d9c5061eca8b86c5cc7e443f80461df2d72d"
SEED=4018

def parent_record():
    assert digest(BASE)==SHA==read(Path("research/GENESIS-17-choices.json"))["hashes"][BASE.name]
    assert digest(BASE15)==SHA15==read(Path("research/research-baseline.json"))["sha256"]
    return read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]

def setup():
    import torch
    b=read(Path("research/research-baseline.json"))
    assert b["study"]=="GENESIS-15" and b["sha256"]==SHA15
    parent_record()
    model,tok=load()
    torch.manual_seed(SEED)
    paths=attach(model)
    ck=torch.load(BASE,weights_only=True,map_location="cpu")
    restore(model,ck["adapter"])
    opt=torch.optim.AdamW(adapter(model).values(),lr=LR)
    opt.load_state_dict(ck["optimizer"])
    model.eval()
    return model,tok,opt,paths
