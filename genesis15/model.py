from pathlib import Path
from genesis11.model import load,attach,restore,adapter,state,language,LR
from autoresearch.runner import read,digest

BASE=Path("runs/GENESIS-14/candidate-2.pt")
SHA="47c1dfaa5e4d3f38974e3fd89db4ff19d611431cdf33f35a0d37712d3aaecc8d"
SEED=4015


def parent_record():
    assert digest(BASE)==SHA==read(Path("research/GENESIS-14-choices.json"))["hashes"][BASE.name]
    inherited=read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    return dict(inherited_mlp_sha256=inherited)


def setup():
    import torch
    baseline=read(Path("research/research-baseline.json"))
    assert baseline["study"]=="GENESIS-14" and baseline["checkpoint"]==BASE.as_posix() and baseline["sha256"]==SHA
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
