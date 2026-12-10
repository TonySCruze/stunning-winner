"""Six opaque actions move a token among twelve locations."""
import random
import torch

N, K = 12, 6


def world(seed):
    rng = random.Random(seed)
    return [list(range(N))] + [rng.sample(range(N), N) for _ in range(K)]


def examples(table, split):
    rows = []
    for a in range(1, K + 1):
        for b in range(K + 1):
            group = "single" if b == 0 else ("novel" if (b-a) % K == 1 else "seen")
            if group == split:
                for x in range(N):
                    rows.append((x, a, b, table[b][table[a][x]]))
    if not rows:
        raise ValueError(split)
    data = torch.tensor(rows)
    return data[:, :3], data[:, 3]
