from pathlib import Path
from genesis11.model import load,attach,restore,adapter,state,language,size,LR
from autoresearch.runner import read,digest

BASE=Path("runs/GENESIS-13/candidate-2.pt")
SHA="c272e0c4aa4772781b1eedc792184b3de5d9e5a6bb63f31bea93b3e9cec6ae0b"
SEED=4014


def setup():
    import torch
    baseline=read(Path("research/research-baseline.json"))
    assert baseline["study"]=="GENESIS-13" and baseline["checkpoint"]==BASE.as_posix()
    assert digest(BASE)==SHA==baseline["sha256"]==read(Path("research/GENESIS-13-choices.json"))["hashes"][BASE.name]
    model,tok=load()
    torch.manual_seed(SEED)
    paths=attach(model)
    ck=torch.load(BASE,weights_only=True,map_location="cpu")
    restore(model,ck["adapter"])
    opt=torch.optim.AdamW(adapter(model).values(),lr=LR)
    opt.load_state_dict(ck["optimizer"])
    model.eval()
    return model,tok,opt,paths
