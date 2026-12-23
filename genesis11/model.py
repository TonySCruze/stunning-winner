"""Frozen Qwen backbone with low-rank updates on the text MLPs."""
from pathlib import Path
from time import perf_counter

from autoresearch.runner import digest, read
from genesis04.prepare import MODEL, check

PARENT = Path("runs/GENESIS-06/epoch3.pt")
SEED = 4011
RANK, ALPHA, DROPOUT = 8, 16, .05
LR = 1e-4


def load():
    import sys
    sys.path.insert(0, str(Path("runs/qwen-deps").resolve()))
    import torch
    import transformers as hf
    torch.set_num_threads(3)
    torch.manual_seed(SEED)
    assert hf.__version__ == "5.4.0"
    tok = hf.AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    model = hf.Qwen3_5ForCausalLM.from_pretrained(
        MODEL, dtype=torch.bfloat16, local_files_only=True).float().eval()
    assert sum(p.numel() for p in model.parameters()) == 752393024
    assert digest(PARENT) == read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    model.model.layers[-1].mlp.load_state_dict(torch.load(PARENT, weights_only=True, map_location="cpu"))
    model.requires_grad_(False)
    return model, tok


def attach(model):
    import torch
    from torch import nn

    class LowRank(nn.Module):
        def __init__(self, base):
            super().__init__()
            self.base = base
            self.a = nn.Parameter(torch.empty(RANK, base.in_features))
            self.b = nn.Parameter(torch.zeros(base.out_features, RANK))
            nn.init.kaiming_uniform_(self.a, a=5**.5)
            self.drop = nn.Dropout(DROPOUT)
            self.scale = ALPHA / RANK

        def forward(self, x):
            return self.base(x) + (self.drop(x) @ self.a.T @ self.b.T) * self.scale

    paths = []
    for i, block in enumerate(model.model.layers):
        for name in ("gate_proj", "up_proj", "down_proj"):
            base = getattr(block.mlp, name)
            assert isinstance(base, nn.Linear)
            paths.append(dict(path=f"model.layers.{i}.mlp.{name}",
                              shape=list(base.weight.shape)))
            setattr(block.mlp, name, LowRank(base))
    assert len(paths) == 72
    return paths


def adapter(model):
    return {n: p for n, p in model.named_parameters() if p.requires_grad}


def state(model):
    return {n: p.detach().cpu().clone() for n, p in adapter(model).items()}


def restore(model, weights):
    import torch
    params = adapter(model)
    assert params.keys() == weights.keys()
    with torch.no_grad():
        for n, p in params.items():
            p.copy_(weights[n])


def encode(tok, text):
    import torch
    ids = tok.encode(text, add_special_tokens=False)
    assert ids
    return torch.tensor([ids], dtype=torch.long)


def language(model, tok, prompt, answer):
    import torch
    prefix = tok.encode(prompt, add_special_tokens=False)
    ids = tok.encode(prompt + answer, add_special_tokens=False)
    assert ids[:len(prefix)] == prefix and len(ids) > len(prefix)
    end = tok.eos_token_id
    x = torch.tensor([ids], dtype=torch.long)
    h = model.model(input_ids=x[:, :-1], use_cache=False).last_hidden_state
    logits = model.lm_head(h[:, len(prefix)-1:])
    labels = x[:, len(prefix):]
    return torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), labels.reshape(-1)), len(ids)


def embedding(model, tok, text):
    return model.model(input_ids=encode(tok, text), use_cache=False).last_hidden_state[:, -1].float()


def jepa(model, tok, view1, view2):
    import torch
    # Separate causal passes, shared encoder, identity predictor, gradients on both views.
    a = embedding(model, tok, view1)
    b = embedding(model, tok, view2)
    return (1 - torch.nn.functional.cosine_similarity(a, b)).mean()


def size(model):
    return dict(total=sum(p.numel() for p in model.parameters()),
                trainable=sum(p.numel() for p in model.parameters() if p.requires_grad))

def geometry(model,tok,states):
    """Compare matched views to cyclic mismatches and distinct statuses on development only."""
    import torch
    from .world import views
    model.eval()
    pairs=[views(s) for s in states]
    with torch.no_grad():
        a=torch.cat([embedding(model,tok,x) for x,_ in pairs])
        b=torch.cat([embedding(model,tok,y) for _,y in pairs])
        a=torch.nn.functional.normalize(a,dim=-1)
        b=torch.nn.functional.normalize(b,dim=-1)
        sim=a@b.T
        n=len(pairs)
        return dict(matched=float(sim.diag().mean()),
                    mismatched=float((sim.sum()-sim.diag().sum())/(n*(n-1))),
                    spread=float((1-a@a.T).sum()/(n*(n-1))))
