"""Simulator, feedback and isolated fits. No holdout rows used here."""
import hashlib
import random
from pathlib import Path

import torch
from adaptation.fit import load_parent, train_rows
from evomind.world import world
from plasticity.task import Episode, adapt, features
from .prepare import DEV, SINGLE, COMBO


def parent(folder, seed):
    return load_parent(Path("runs/P02") if seed in DEV else folder, seed)


def draws(seed):
    rng = random.Random(230000 + seed)
    return [rng.sample(range(n), k) for n, k in ((12, 4), (12, 6), (12, 6), (16, 6))]


def swap(values, indices):
    for i, j in zip(indices[::2], indices[1::2]):
        values[i], values[j] = values[j], values[i]


def setup(seed, kind):
    if kind not in SINGLE + COMBO:
        raise ValueError(kind)
    starts, one, two, coords = draws(seed)
    obs, table = list(range(12)), world(seed)
    if "I" in kind:
        swap(obs, starts)
    if "D" in kind:
        swap(table[1], one)
        swap(table[2], two)
    idx = torch.tensor(coords) if "C" in kind else torch.arange(16)
    return torch.tensor(obs), torch.tensor(table), (idx, idx, torch.ones(len(idx)))


def trials(seed, kind):
    obs, table, link = setup(seed, kind)
    g = torch.Generator().manual_seed(190000 + seed)
    data, batches = train_rows(), []
    for _ in range(40):
        rows = data[torch.randint(len(data), (64,), generator=g)]
        x, a, b = rows.unbind(1)
        group = torch.rand(64, 12, generator=g).argsort(1) < 6
        bit = group.gather(1, table[b, table[a, x]][:, None])
        batches.append((torch.stack((obs[x], a, b), 1), group, bit))
    return link, batches


def probe(seed, source, kind):
    link, batches = trials(seed, kind)
    return features(Episode(seed, source, link, "full"), batches), link, batches


def update(seed, source, link, batches, arm):
    net = Episode(seed, source, link, arm)
    adapt(net, arm, batches)
    h = hashlib.sha256()
    for p in net.parameters():
        h.update(p.detach().contiguous().numpy().tobytes())
    return net.eval(), dict(sha256=h.hexdigest(), total=net.count,
                            active=sum(p.numel() for p in net.parameters() if p.requires_grad))
