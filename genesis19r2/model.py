from pathlib import Path
from genesis19.model import ROOTS,BASE,MLP,SHA,SEED,ARMS as MATCHED_ARMS,TRAIN,render,release
from genesis11.model import adapter,restore

ARMS=(*MATCHED_ARMS,"2b-native")

def load(arm,checkpoint=None,training=False):
    import sys
    sys.path.insert(0,str(Path("runs/qwen-deps").resolve()))
    import torch,transformers as hf
    from torch import nn
    from torch.ao.nn.quantized.dynamic import Linear as QLinear
    assert hf.__version__=="5.4.0"
    torch.set_num_threads(3)
    torch.manual_seed(SEED)
    torch.backends.quantized.engine="onednn"
    path=ROOTS[arm.split("-")[0]]
    tok=hf.AutoTokenizer.from_pretrained(path,local_files_only=True)
    model=hf.Qwen3_5ForCausalLM.from_pretrained(path,dtype=torch.bfloat16,local_files_only=True).eval()
    count=sum(p.numel() for p in model.parameters())
    if arm=="2b-native":
        model.requires_grad_(False)
        return model,tok,dict(backbone=count,trainable=0,packed_linears=0,
                              precision="native bfloat16",projections=0,dtype="CPU")
    lineage="lineage" in arm
    last=len(model.model.layers)-1
    if lineage:
        model.model.layers[-1].mlp.float().load_state_dict(torch.load(MLP,weights_only=True,map_location="cpu"))
    # Pack frozen linear weights one at a time. Keep the final MLP and tied
    # output embedding in float32 for trainable adapters and output scoring.
    names=[n for n,m in model.named_modules() if isinstance(m,nn.Linear)
           and n!="lm_head" and not n.startswith(f"model.layers.{last}.mlp.")]
    for name in names:
        mod=model.get_submodule(name)
        mod.float()
        mod.qconfig=torch.ao.quantization.default_dynamic_qconfig
        packed=QLinear.from_float(mod)
        parent,_,key=name.rpartition(".")
        setattr(model.get_submodule(parent),key,packed)
        del mod,packed
    model.float().requires_grad_(False)
    model.tie_weights()
    class LowRank(nn.Module):
        def __init__(self,base):
            super().__init__()
            self.base=base
            self.a=nn.Parameter(torch.empty(8,base.in_features))
            self.b=nn.Parameter(torch.zeros(base.out_features,8))
            nn.init.kaiming_uniform_(self.a,a=5**.5)
            self.drop=nn.Dropout(.05)
        def forward(self,x):
            return self.base(x)+(self.drop(x) @ self.a.T @ self.b.T)*2
    torch.manual_seed(SEED)
    for i,layer in enumerate(model.model.layers):
        if lineage or i==last:
            for name in ("gate_proj","up_proj","down_proj"):
                setattr(layer.mlp,name,LowRank(getattr(layer.mlp,name)))
    if lineage:
        restore(model,torch.load(BASE,weights_only=True,map_location="cpu")["adapter"])
    for n,p in model.named_parameters():
        if n.endswith((".a",".b")):
            p.requires_grad_(n.startswith(f"model.layers.{last}.mlp."))
    if checkpoint:
        restore(model,torch.load(checkpoint,weights_only=True,map_location="cpu")["adapter"])
    return model,tok,dict(backbone=count,trainable=sum(p.numel() for p in model.parameters() if p.requires_grad),
                          packed_linears=len(names),precision="dynamic int8 linears, float32 final MLP and adapters",
                          projections=3,dtype="CPU")


def predict(model,tok,chat):
    import torch
    from genesis04.study import final
    prompt=render(tok,chat)
    x=tok(prompt,return_tensors="pt",add_special_tokens=False)
    stops=list(dict.fromkeys([tok.eos_token_id,tok.convert_tokens_to_ids("<|im_end|>"),
                             tok.convert_tokens_to_ids("<|endoftext|>")]))
    model.eval()
    with torch.inference_mode():
        y=model.generate(**x,do_sample=False,max_new_tokens=16,eos_token_id=stops,
                         pad_token_id=tok.pad_token_id,use_cache=True)
    ids,ended,n=final(y[0,x.input_ids.shape[1]:].tolist(),False,None,stops)
    return dict(text=tok.decode(ids,skip_special_tokens=True),ended=ended,tokens=n,inputs=x.input_ids.shape[1])
