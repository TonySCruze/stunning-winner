"""Fit on single changes only. Lock both policies before adapting test parents."""
import sys
import time
from pathlib import Path

import torch
from plasticity.choose import Selector
from plasticity.study import settings
from .prepare import ARMS, DEV, TEST, SINGLE, COMBO
from .study import records, write
from .task import parent, probe


def threshold(x):
    return "freeze" if x[1] >= .95 else "channel"


def choose(folder):
    settings()
    dev = records(folder, DEV)
    start = time.perf_counter()
    torch.manual_seed(712)
    x = torch.tensor([r["meta"]["features"] for r in dev])
    y = torch.tensor([[r["results"][a]["utility"] for a in ARMS] for r in dev])
    net = Selector(x)
    opt = torch.optim.AdamW(net.parameters(), lr=.01)
    for _ in range(600):
        opt.zero_grad(set_to_none=True)
        torch.nn.functional.mse_loss(net(x), y).backward()
        opt.step()
    print("Selector seconds", time.perf_counter()-start, flush=True)
    net.eval()
    size = sum(p.numel() for p in net.state_dict().values())
    if size > 1000:
        raise ValueError("Capacity exceeded")
    decisions = {}
    for s in TEST:
        source, digest, _ = parent(folder, s)
        for k in SINGLE + COMBO:
            values, _, _ = probe(s, source, k)
            with torch.no_grad():
                scores = net(torch.tensor(values))
            if not torch.isfinite(scores).all():
                raise ArithmeticError("Invalid utilities")
            decisions[f"{s}-{k}"] = dict(features=values, parent=digest, scores=scores.tolist(),
                                         action=ARMS[int(scores.argmax())], threshold=threshold(values))
    return dict(arms=list(ARMS), scalars=size, choices=decisions,
                weights={k: v.tolist() for k, v in net.state_dict().items()})


if __name__ == "__main__":
    write(Path(sys.argv[2]), choose(Path(sys.argv[1])))
