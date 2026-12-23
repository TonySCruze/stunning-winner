from pathlib import Path
from genesis11.model import load,attach,restore,adapter,state,language,size,LR
from autoresearch.runner import read,digest

BASE=Path("runs/GENESIS-12/language-2.pt")
SHA="316b6cc19739edd5cd76889750ab0571d2e516b8ebc5f7879c9569c18a00627d"
SEED=4013


def setup():
    import torch
    assert digest(BASE)==SHA==read(Path("research/GENESIS-12-choices.json"))["hashes"]["language-2.pt"]
    model,tok=load()
    torch.manual_seed(SEED)
    paths=attach(model)
    ck=torch.load(BASE,weights_only=True,map_location="cpu")
    restore(model,ck["adapter"])
    opt=torch.optim.AdamW(adapter(model).values(),lr=LR)
    opt.load_state_dict(ck["optimizer"])
    model.eval()
    return model,tok,opt,paths
