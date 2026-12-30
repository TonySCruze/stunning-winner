from pathlib import Path
from genesis11.model import adapter, state, restore, language

SEED = 4020
RANK, ALPHA, DROPOUT, LR = 8, 16, 0.05, 1e-4
MODEL_DIR = Path("models/Qwen3.5-0.8B")
BASE = Path("runs/GENESIS-15/candidate-2.pt")
MLP = Path("runs/GENESIS-06/epoch3.pt")
SHA = "b1d30f24164e92e58e6f22b76267d9c5061eca8b86c5cc7e443f80461df2d72d"
ARMS = ("08-stock", "08-fresh-trained", "08-lineage", "08-lineage-trained")
TRAIN = ("08-fresh-trained", "08-lineage-trained")
EVAL_STOCK = ("08-stock", "08-lineage")


def attach(model):
    import torch
    from torch import nn

    class LowRank(nn.Module):
        def __init__(self, base):
            super().__init__()
            self.base = base
            self.a = nn.Parameter(torch.empty(RANK, base.in_features, dtype=torch.float32))
            self.b = nn.Parameter(torch.zeros(base.out_features, RANK, dtype=torch.float32))
            nn.init.kaiming_uniform_(self.a, a=5 ** 0.5)
            self.drop = nn.Dropout(DROPOUT)
            self.scale = ALPHA / RANK

        def forward(self, x):
            return self.base(x) + (self.drop(x) @ self.a.T @ self.b.T) * self.scale

    n = 0
    for layer in model.model.layers:
        for name in ("gate_proj", "up_proj", "down_proj"):
            setattr(layer.mlp, name, LowRank(getattr(layer.mlp, name)))
            n += 1
    assert n == 72
    return n


def load(arm, checkpoint=None):
    import sys
    sys.path.insert(0, str(Path("runs/qwen-deps").resolve()))
    import torch
    import transformers as hf

    assert hf.__version__ == "5.4.0"
    torch.set_num_threads(3)
    torch.manual_seed(SEED)
    tok = hf.AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    model = hf.Qwen3_5ForCausalLM.from_pretrained(
        MODEL_DIR, dtype=torch.bfloat16, local_files_only=True
    ).float().eval()
    backbone = sum(p.numel() for p in model.parameters())
    assert backbone == 752393024
    model.requires_grad_(False)
    lineage = "lineage" in arm
    if lineage:
        model.model.layers[-1].mlp.load_state_dict(
            torch.load(MLP, weights_only=True, map_location="cpu")
        )
    projections = 0
    if arm != "08-stock":
        torch.manual_seed(SEED)
        projections = attach(model)
        if lineage:
            restore(model, torch.load(BASE, weights_only=True, map_location="cpu")["adapter"])
        if checkpoint:
            restore(model, torch.load(checkpoint, weights_only=True, map_location="cpu")["adapter"])
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return model, tok, dict(
        backbone=backbone,
        trainable=trainable,
        projections=projections,
        precision="native float32 CPU (loaded from BF16)",
        dtype="CPU",
    )


def render(tok, chat):
    p = tok.apply_chat_template(chat, enable_thinking=False, add_generation_prompt=True, tokenize=False)
    assert p.rstrip().endswith("</think>")
    return p


def predict(model, tok, chat):
    import torch
    from genesis04.study import final

    prompt = render(tok, chat)
    x = tok(prompt, return_tensors="pt", add_special_tokens=False)
    stops = list(dict.fromkeys([
        tok.eos_token_id,
        tok.convert_tokens_to_ids("<|im_end|>"),
        tok.convert_tokens_to_ids("<|endoftext|>"),
    ]))
    model.eval()
    with torch.inference_mode():
        y = model.generate(
            **x,
            do_sample=False,
            max_new_tokens=16,
            eos_token_id=stops,
            pad_token_id=tok.pad_token_id,
            use_cache=True,
        )
    ids, ended, n = final(y[0, x.input_ids.shape[1]:].tolist(), False, None, stops)
    return dict(
        text=tok.decode(ids, skip_special_tokens=True),
        ended=ended,
        tokens=n,
        inputs=x.input_ids.shape[1],
    )


def release():
    import gc
    gc.collect()
