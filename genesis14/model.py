from pathlib import Path
from genesis11.model import load,attach,restore,adapter,state,language,size,LR
from autoresearch.runner import read,digest

BASE=Path("runs/GENESIS-13/candidate-2.pt")
SHA="c272e0c4aa4772781b1eedc792184b3de5d9e5a6bb63f31bea93b3e9cec6ae0b"
SEED=4014


def parent_record():
    # Resolve the frozen study parent even after the active baseline advances.
    assert digest(BASE)==SHA==read(Path("research/GENESIS-13-choices.json"))["hashes"][BASE.name]
    inherited=read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    return dict(inherited_mlp_sha256=inherited)


def setup():
    import torch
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
