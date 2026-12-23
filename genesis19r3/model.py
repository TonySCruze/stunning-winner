from pathlib import Path
from genesis19.model import ROOTS,SEED
from genesis11.model import restore

def load_native(checkpoint):
    import sys
    sys.path.insert(0,str(Path("runs/qwen-deps").resolve()))
    import torch,transformers as hf
    from torch import nn
    assert hf.__version__=="5.4.0"
    torch.set_num_threads(3)
    torch.manual_seed(SEED)
    path=ROOTS["2b"]
    tok=hf.AutoTokenizer.from_pretrained(path,local_files_only=True)
    model=hf.Qwen3_5ForCausalLM.from_pretrained(path,dtype=torch.bfloat16,local_files_only=True).eval()
    count=sum(p.numel() for p in model.parameters())
    model.requires_grad_(False)
    class LowRank(nn.Module):
        def __init__(self,base):
            super().__init__()
            self.base=base
            self.a=nn.Parameter(torch.empty(8,base.in_features))
            self.b=nn.Parameter(torch.zeros(base.out_features,8))
            self.drop=nn.Dropout(.05)
        def forward(self,x):
            y=self.base(x)
            delta=(self.drop(x.float()) @ self.a.T @ self.b.T)*2
            return y+delta.to(y.dtype)
    for name in ("gate_proj","up_proj","down_proj"):
        layer=model.model.layers[-1].mlp
        setattr(layer,name,LowRank(getattr(layer,name)))
    restore(model,torch.load(checkpoint,weights_only=True,map_location="cpu")["adapter"])
    model.requires_grad_(False).eval()
    return model,tok,dict(backbone=count,adapter=196608,trainable=0,precision="native bfloat16 with float32 LoRA updates")
