"""Load the selected checkpoint for inference only."""
from pathlib import Path
from genesis11.model import load,attach,restore,PARENT
from autoresearch.runner import read,digest

BASE=Path("runs/GENESIS-15/candidate-2.pt")
SHA="b1d30f24164e92e58e6f22b76267d9c5061eca8b86c5cc7e443f80461df2d72d"
SEED=4016


def parent_record():
    assert digest(BASE)==SHA==read(Path("research/GENESIS-15-choices.json"))["hashes"][BASE.name]
    inherited=read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    assert digest(PARENT)==inherited
    return inherited


def setup():
    import torch
    b=read(Path("research/research-baseline.json"))
    assert b["study"]=="GENESIS-15" and b["checkpoint"]==BASE.as_posix() and b["sha256"]==SHA
    parent_record()
    model,tok=load()
    torch.manual_seed(SEED)
    paths=attach(model)
    ck=torch.load(BASE,weights_only=True,map_location="cpu")
    restore(model,ck["adapter"])
    model.eval().requires_grad_(False)
    return model,tok,paths
