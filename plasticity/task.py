"""Independent episodes, binary feedback and controlled update actions."""
import hashlib
import math
import time
from pathlib import Path

import torch
from torch.nn.functional import normalize

from adaptation.fit import GROUPS, load_parent, side, train_rows
from internal.fit import Environment, Network, objective
from replication.score import oracle
from .prepare import DEV, TEST

ACTIONS = ("freeze", "channel", "readout", "block", "after", "full")
KINDS = ("unchanged", "rewired", "width8", "width4", "renamed")
STRESS = "width6"
CFG = dict(id="H4-P02", train=DEV, test=TEST, steps=40, batch=64, seed=712,
           actions=list(ACTIONS), conditions=list(KINDS), stress=STRESS)


def parent(folder, seed):
    return load_parent(Path("runs/A01") if seed in DEV else folder, seed)


def change(seed, kind):
    if kind not in (*KINDS, STRESS):
        raise ValueError(kind)
    gen = torch.Generator().manual_seed(140000+seed)
    left = right = torch.arange(16)
    signs = torch.ones(16)
    labels = torch.arange(12)
    if kind.startswith("width"):
        left = right = torch.randperm(16, generator=gen)[:int(kind[5:])]
        signs = signs[:len(left)]
    if kind == "rewired":
        right = torch.randperm(16, generator=gen)
        signs = torch.randint(2, (16,), generator=gen)*2.-1
    if kind == "renamed":
        while (labels == torch.arange(12)).any():
            labels = torch.randperm(12, generator=gen)
    return (left, right, signs), labels


class Episode(Network):
    def __init__(self, seed, source, link, arm):
        super().__init__(seed, "fixed")
        self.load_state_dict(source)
        self.link = link
        if arm == "after":
            self.after = side(seed)
        active = GROUPS[arm] if arm != "freeze" else ()
        for k, p in self.named_parameters():
            p.requires_grad_(k.split(".")[0] in active)
        self.count = sum(p.numel() for p in self.parameters())
        if self.count + 1000 > 1_100_000:
            raise ValueError("Insufficient capacity for selector")

    def transmit(self, h):
        i, j, sign = self.link
        z = ((h @ self.down[:, i]) * sign) @ self.up[j]
        if hasattr(self, "after"):
            z = z + self.after(z)
        return normalize(z, dim=-1) * math.sqrt(512)


def trials(seed, labels):
    g = torch.Generator().manual_seed(190000+seed)
    data, env = train_rows(), Environment(seed)
    result = []
    for _ in range(CFG["steps"]):
        x = data[torch.randint(len(data), (CFG["batch"],), generator=g)]
        group = torch.rand(len(x), 12, generator=g).argsort(1) < 6
        result.append((x, group, env.answer(x, group[:, labels])))
    return result


def features(net, batches):
    # No action, condition, labels or channel width supplied to the selector.
    x, group, bit = [torch.cat(z) for z in zip(*batches[:4])]
    h = net.first(x[:, 0], x[:, 1])
    z = net.transmit(h)
    logits = net.last(z, x[:, 2])
    loss = objective(logits, group, bit)
    grads = torch.autograd.grad(loss, tuple(net.parameters()))
    prob = logits.detach().softmax(1)
    agreed = group.gather(1, prob.argmax(1, keepdim=True)) == bit
    values = [float(loss.detach()), float(agreed.float().mean()), float(prob.amax(1).mean()),
              float(torch.special.entr(prob).sum(1).mean()), float(z.detach().mean(0).norm()),
              float(torch.cosine_similarity(h.detach(), z.detach()).mean())]
    for module in GROUPS["full"]:
        energy = sum(g.square().sum() for (k, _), g in zip(net.named_parameters(), grads)
                     if k.split(".")[0] == module)
        values.append(math.log(float(energy)+1e-12))
    if not all(math.isfinite(v) for v in values):
        raise ValueError("Diagnostic failure")
    return values


def adapt(net, arm, batches):
    if arm == "freeze":
        return
    fixed = {k: p.detach().clone() for k, p in net.named_parameters() if not p.requires_grad}
    active = [p for p in net.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(active, lr=.01 if arm == "readout" else .001)
    for x, group, bit in batches:
        opt.zero_grad(set_to_none=True)
        loss = objective(net(x), group, bit)
        if not torch.isfinite(loss):
            raise ArithmeticError("Nonfinite objective")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(active, 1., error_if_nonfinite=True)
        opt.step()
    if any(not torch.equal(v, net.state_dict()[k]) for k, v in fixed.items()):
        raise ValueError("Frozen parameter changed")


@torch.no_grad()
def evaluate(net, seed, labels):
    # Exact outcomes are available here only after the episode.
    rows = oracle(seed)[1]["seen" if seed in DEV else "novel"]
    rows = rows[rows[:, 1] >= 5]
    n = len(rows)
    if n != (120 if seed in DEV else 24):
        raise ValueError("Split mismatch")
    def hits(target):
        out = net(rows[:, :3])
        if not torch.isfinite(out).all():
            raise ArithmeticError("Nonfinite evaluation")
        return int((out.argmax(1) == target).sum())
    current = hits(labels[rows[:, 3]])
    link = net.link
    net.link = change(seed, "unchanged")[0]
    retained = hits(rows[:, 3])
    net.link = link
    return dict(current=current, retained=retained, n=n,
                utility=(3*current+retained)/(4*n))


def run_arm(seed, source, link, labels, arm, batches):
    net = Episode(seed, source, link, arm)
    start = time.perf_counter()
    adapt(net, arm, batches)
    seconds = time.perf_counter()-start
    result = evaluate(net.eval(), seed, labels)
    result.update(seconds=seconds, total=net.count,
                  trainable=sum(p.numel() for p in net.parameters() if p.requires_grad))
    # Compact fingerprints for deterministic reconstruction from fixed parents.
    h = hashlib.sha256()
    for p in net.parameters():
        h.update(p.detach().contiguous().numpy().tobytes())
    result["sha256"] = h.hexdigest()
    return result
