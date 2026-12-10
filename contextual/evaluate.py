"""Compose permutation matrices and align labels by observed input."""
import torch
from combined.evaluate import permutation
from combined.task import draws
from replication.score import oracle
from .prepare import DEV, TEST


def cases(seed):
    moves, splits = oracle(seed)
    rows = splits["seen" if seed in DEV else "novel"]
    rows = rows[rows[:, 1] >= 5]
    starts, one, two, _ = draws(seed)
    matrices = torch.eye(12)[moves]
    for i, indices in enumerate((one, two), 1):
        matrices[i] = permutation(indices) @ matrices[i]
    observed, a, b, old = rows.unbind(1)
    # The observation permutation is its own inverse.
    x = permutation(starts).argmax(1)[observed]
    y = torch.bmm(matrices[a, x, None, :], matrices[b]).squeeze(1).argmax(1)
    if seed in TEST and not (old != y).any():
        raise ValueError("Inconclusive, zero conflicts")
    return rows[:, :3], y.tolist(), old.tolist()


@torch.no_grad()
def predict(net, inputs, cue=None):
    logits = net(inputs) if cue is None else net(inputs, cue)
    if not torch.isfinite(logits).all():
        raise ArithmeticError("Invalid logits")
    return logits.argmax(1).tolist()


def counts(current, returned, y, old):
    rows = list(zip(current, returned, y, old, strict=True))
    conflict = [r for r in rows if r[2] != r[3]]
    return dict(n=len(rows), conflicts=len(conflict),
                changed=sum(c == a for c, _, a, _ in rows),
                retained=sum(r == b for _, r, _, b in rows),
                learned=sum(c == a for c, _, a, _ in conflict),
                both=sum(c == a and r == b for c, r, a, b in conflict))
