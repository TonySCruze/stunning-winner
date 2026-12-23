from pathlib import Path
from genesis11.model import adapter,state,restore,language
from autoresearch.runner import read

SEED=4019
ROOTS={"2b":Path("models/Qwen3.5-2B"),"08":Path("models/Qwen3.5-0.8B")}
BASE=Path("runs/GENESIS-15/candidate-2.pt")
MLP=Path("runs/GENESIS-06/epoch3.pt")
SHA="b1d30f24164e92e58e6f22b76267d9c5061eca8b86c5cc7e443f80461df2d72d"
ARMS=("2b-stock","2b-trained","08-stock","08-trained","08-lineage","08-lineage-trained")
TRAIN=("2b-trained","08-trained","08-lineage-trained")

def attach(model):
    import torch
    from torch import nn
    class LowRank(nn.Module):
        def __init__(self,base):
            super().__init__()
            self.base=base
            self.a=nn.Parameter(torch.empty(8,base.in_features,dtype=torch.float32))
            self.b=nn.Parameter(torch.zeros(base.out_features,8,dtype=torch.float32))
            nn.init.kaiming_uniform_(self.a,a=5**.5)
            self.drop=nn.Dropout(.05)
        def forward(self,x):
            y=self.base(x)
            delta=(self.drop(x.float()) @ self.a.T @ self.b.T)*2
            return y+delta.to(y.dtype)
    n=0
    for layer in model.model.layers:
        for name in ("gate_proj","up_proj","down_proj"):
            setattr(layer.mlp,name,LowRank(getattr(layer.mlp,name)))
            n+=1
    return n

def load(arm,checkpoint=None,training=False):
    import sys,gc
    sys.path.insert(0,str(Path("runs/qwen-deps").resolve()))
    import torch,transformers as hf
    assert hf.__version__=="5.4.0"
    torch.set_num_threads(3)
    torch.manual_seed(SEED)
    size=arm.split("-")[0]
    path=ROOTS[size]
    tok=hf.AutoTokenizer.from_pretrained(path,local_files_only=True)
    model=hf.Qwen3_5ForCausalLM.from_pretrained(path,dtype=torch.bfloat16,local_files_only=True).eval()
    model.requires_grad_(False)
    if "lineage" in arm:
        model.model.layers[-1].mlp.load_state_dict(torch.load(MLP,weights_only=True,map_location="cpu"))
    torch.manual_seed(SEED)
    layers=attach(model)
    if "lineage" in arm:
        restore(model,torch.load(BASE,weights_only=True,map_location="cpu")["adapter"])
    if checkpoint:
        restore(model,torch.load(checkpoint,weights_only=True,map_location="cpu")["adapter"])
    if training:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
    return model,tok,dict(backbone=sum(p.numel() for p in model.parameters() if not p.requires_grad),
                          trainable=sum(p.numel() for p in model.parameters() if p.requires_grad),
                          projections=layers,dtype="bfloat16 backbone, float32 adapters")

def render(tok,chat):
    p=tok.apply_chat_template(chat,enable_thinking=False,add_generation_prompt=True,tokenize=False)
    assert p.rstrip().endswith("</think>")
    return p

def predict(model,tok,chat):
    import torch
    from genesis04.study import final
    p=render(tok,chat)
    x=tok(p,return_tensors="pt",add_special_tokens=False)
    stops=[tok.eos_token_id,tok.convert_tokens_to_ids("<|endoftext|>")]
    model.eval()
    with torch.inference_mode():
        y=model.generate(**x,do_sample=False,max_new_tokens=16,eos_token_id=stops,
                         pad_token_id=tok.pad_token_id,use_cache=True)
    ids,ended,n=final(y[0,x.input_ids.shape[1]:].tolist(),False,None,stops)
    return dict(text=tok.decode(ids,skip_special_tokens=True),ended=ended,tokens=n,inputs=x.input_ids.shape[1])

def release():
    import gc
    gc.collect()
