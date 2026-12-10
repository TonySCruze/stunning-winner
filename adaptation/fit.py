"""Isolated adaptation arms. Store only updated tensors in each child checkpoint."""
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import torch
from torch import nn
from torch.nn.functional import normalize

from evomind.lab import save
from internal.fit import CFG, Environment, Network, episodes, identity, objective
from .prepare import WORLDS

BACKBONE = ("location", "action", "position", "block", "readout")
CHANNEL = ("down", "up")
SIDES = ("before", "after")
GROUPS = {k: (k,) for k in BACKBONE + CHANNEL + SIDES}
GROUPS.update(channel=CHANNEL, backbone=BACKBONE, full=BACKBONE + CHANNEL, both=SIDES)
SPEC = dict(id="H4-A01", worlds=WORLDS, steps=80, batch=96, rate=.001,
            cap=1_100_000, rank=8, threads=2, first_actions=[1, 2, 3, 4])


def filehash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def key(seed, arm, parent):
    return (SPEC, seed, arm, parent, filehash(Path(__file__)), identity())


def load_parent(folder, seed):
    path = folder / f"{seed}-fixed.pt"
    state = torch.load(path, weights_only=True, map_location="cpu")
    if state["key"] != (identity(), seed, "fixed") or state["step"] != CFG["steps"]:
        raise ValueError("Invalid source checkpoint")
    return state["model"], filehash(path), state["seconds"]


def side(seed):
    torch.manual_seed(90000 + seed)
    layer = nn.Sequential(nn.Linear(512, SPEC["rank"], bias=False),
                          nn.Linear(SPEC["rank"], 512, bias=False))
    nn.init.zeros_(layer[1].weight)
    return layer


class Variant(Network):
    def __init__(self, seed, source, arm):
        super().__init__(seed, "fixed")
        self.load_state_dict(source)
        if arm != "intact":
            replacement = Network(seed+1000, "fixed")
            with torch.no_grad():
                self.down.copy_(replacement.down)
                self.up.copy_(replacement.up)
        groups = () if arm in ("intact", "damaged") else GROUPS[arm]
        for name in SIDES:
            if name in groups:
                setattr(self, name, side(seed))
        for name, p in self.named_parameters():
            p.requires_grad_(name.split(".")[0] in groups)
        self.count = sum(p.numel() for p in self.parameters())
        if self.count > SPEC["cap"]:
            raise ValueError("Exceeds fixed capacity")

    def transmit(self, h):
        if hasattr(self, "before"):
            h = h + self.before(h)
        z = (h @ self.down) @ self.up
        if hasattr(self, "after"):
            z = z + self.after(z)
        return normalize(z, dim=-1) * (512 ** .5)


def train_rows():
    data = episodes()
    return data[data[:, 1] <= 4]


def stream(seed):
    gen = torch.Generator().manual_seed(70000+seed)
    data = train_rows()
    env = Environment(seed)
    for _ in range(SPEC["steps"]):
        x = data[torch.randint(len(data), (SPEC["batch"],), generator=gen)]
        group = torch.rand(len(x), 12, generator=gen).argsort(1) < 6
        yield x, group, env.answer(x, group)


def adapt(net, seed):
    frozen = {k: v.detach().clone() for k, v in net.named_parameters() if not v.requires_grad}
    active = {k: v for k, v in net.named_parameters() if v.requires_grad}
    opt = torch.optim.AdamW(active.values(), lr=SPEC["rate"])
    t = time.perf_counter()
    for x, group, answer in stream(seed):
        opt.zero_grad(set_to_none=True)
        loss = objective(net(x), group, answer)
        if not torch.isfinite(loss):
            raise ArithmeticError("Nonfinite loss")
        loss.backward()
        nn.utils.clip_grad_norm_(active.values(), 1., error_if_nonfinite=True)
        opt.step()
    elapsed = time.perf_counter()-t
    for k, v in frozen.items():
        if not torch.equal(v, net.state_dict()[k]):
            raise ValueError(f"Frozen tensor changed: {k}")
    return {k: v.detach().clone() for k, v in active.items()}, elapsed


def fit(job):
    folder, seed = job
    torch.set_num_threads(SPEC["threads"])
    torch.use_deterministic_algorithms(True)
    source, parent, _ = load_parent(folder, seed)
    order = list(GROUPS)
    offset = seed % len(order)
    for arm in order[offset:] + order[:offset]:
        path = folder / f"{seed}-adapt-{arm}.pt"
        expected = key(seed, arm, parent)
        if path.exists():
            if torch.load(path, weights_only=True)["key"] != expected:
                raise ValueError("Incompatible child checkpoint")
            continue
        try:
            net = Variant(seed, source, arm)
            delta, seconds = adapt(net, seed)
            save(path, dict(key=expected, weights=delta, seconds=seconds, frozen_verified=True))
        except Exception as exc:
            with (folder / f"{seed}-errors.jsonl").open("a") as f:
                f.write(json.dumps([arm, repr(exc)])+"\n")
            raise
    return seed


def main(folder):
    with ProcessPoolExecutor(max_workers=2) as pool:
        for s in pool.map(fit, [(folder, s) for s in WORLDS]):
            print("Adapted", s, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
