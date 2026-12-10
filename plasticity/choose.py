"""Learn a value for each mask, then freeze all held-out decisions."""
import json
import sys
import time
from pathlib import Path

import torch
from torch import nn
from .study import diagnostics, records, settings
from .task import ACTIONS, CFG, TEST, KINDS, STRESS, parent


class Selector(nn.Module):
    def __init__(self, x):
        super().__init__()
        self.register_buffer("center", x.mean(0))
        self.register_buffer("scale", x.std(0).clamp_min(1e-5))
        self.net = nn.Sequential(nn.Linear(x.shape[1], 16), nn.Tanh(),
                                 nn.Linear(16, len(ACTIONS)))

    def forward(self, x):
        return self.net((x-self.center)/self.scale)


def train(dev):
    torch.manual_seed(CFG["seed"])
    x = torch.tensor([r["features"] for r in dev])
    targets = torch.tensor([[r["results"][a]["utility"] for a in ACTIONS] for r in dev])
    net = Selector(x)
    opt = torch.optim.AdamW(net.parameters(), lr=.01)
    for _ in range(600):
        opt.zero_grad(set_to_none=True)
        loss = nn.functional.mse_loss(net(x), targets)
        loss.backward()
        opt.step()
    return net.eval(), ACTIONS[int(targets.mean(0).argmax())]


def main(folder, destination):
    settings()
    dev = records(folder, True)
    start = time.perf_counter()
    net, constant = train(dev)
    seconds = time.perf_counter()-start
    count = sum(p.numel() for p in net.parameters())
    size = sum(v.numel() for v in net.state_dict().values())
    if size > 1000:
        raise ValueError("Exceeded reserved selector capacity")
    choice = {}
    for seed in TEST:
        source, digest, _ = parent(folder, seed)
        for kind in (*KINDS, STRESS):
            x, _ = diagnostics(seed, source, kind)
            with torch.inference_mode():
                pred = net(torch.tensor(x))
            if not torch.isfinite(pred).all():
                raise ArithmeticError("Invalid prediction")
            choice[f"{seed}-{kind}"] = dict(action=ACTIONS[int(pred.argmax())],
                features=x, parent=digest, values=pred.tolist())
    report = dict(config=CFG, actions=list(ACTIONS), constant=constant, parameters=count,
                  scalars=size, weights={k: v.tolist() for k, v in net.state_dict().items()},
                  choices=choice)
    contents = json.dumps(report, indent=2, allow_nan=False)
    if destination.exists() and destination.read_text() != contents:
        raise ValueError("Refusing to replace a different decision file")
    if not destination.exists():
        destination.write_text(contents)
    print("Fit seconds", seconds, "parameters", count, "constant", constant,
          "precommitted episodes", len(choice))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
