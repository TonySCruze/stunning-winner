"""Score using the independent replication oracle and permutation matrices."""
import torch
from replication.score import oracle
from .prepare import DEV
from .task import draws


def permutation(indices):
    order = torch.arange(12)
    pairs = torch.tensor(indices).reshape(-1, 2)
    order[pairs.flatten()] = pairs.flip(1).flatten()
    return torch.eye(12)[order]


def cases(seed, kind):
    moves, splits = oracle(seed)
    rows = splits["seen" if seed in DEV else "novel"]
    rows = rows[rows[:, 1] >= 5]
    clean = rows[:, :3]
    changed = clean.clone()
    starts, one, two, _ = draws(seed)
    if "I" in kind:
        changed[:, 0] = permutation(starts).argmax(1)[clean[:, 0]]
    matrices = torch.eye(12)[moves]
    if "D" in kind:
        for i, indices in enumerate((one, two), 1):
            matrices[i] = permutation(indices) @ matrices[i]
    x, a, b = clean.unbind(1)
    targets = torch.bmm(matrices[a, x, None, :], matrices[b]).squeeze(1).argmax(1)
    return changed, targets, clean, rows[:, 3]


@torch.no_grad()
def evaluate(net, seed, kind, arm):
    changed, targets, clean, original = cases(seed, kind)
    n = len(clean)
    if n != (120 if seed in DEV else 24):
        raise ValueError("Split mismatch")
    current = net(changed)
    link = net.link
    net.link = (torch.arange(16), torch.arange(16), torch.ones(16))
    returned = net(clean)
    net.link = link
    if not all(torch.isfinite(v).all() for v in (current, returned)):
        raise ArithmeticError("Invalid logits")
    c = int((current.argmax(1) == targets).sum())
    r = int((returned.argmax(1) == original).sum())
    return dict(current=c, retained=r, n=n, utility=(3*c+r)/(4*n)-.02*(arm != "freeze"))
