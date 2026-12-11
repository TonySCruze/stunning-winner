"""Independent matrix-based scoring sets indexed by observed inputs."""
import torch
from combined.evaluate import permutation
from combined.task import draws
from replication.score import oracle
from contextual.evaluate import predict, counts

STRATA = ('acquisition', 'familiar', 'novel')

def cases(seed, stratum):
    if stratum not in STRATA:
        raise ValueError('Unknown stratum')
    moves, splits = oracle(seed)
    if stratum == 'acquisition':
        rows = splits['seen']
        rows = rows[rows[:, 1] <= 4]
    elif stratum == 'familiar':
        rows = splits['seen']
        rows = rows[((rows[:, 1] == 5) & (rows[:, 2] == 1)) | ((rows[:, 1] == 6) & (rows[:, 2] == 2))]
    else:
        rows = splits['novel']
        rows = rows[rows[:, 1] >= 5]
    starts, one, two, _ = draws(seed)
    matrices = torch.eye(12)[moves]
    for i, indices in enumerate((one, two), 1):
        matrices[i] = permutation(indices) @ matrices[i]
    observed, a, b, old = rows.unbind(1)
    x = permutation(starts).argmax(1)[observed]
    y = torch.bmm(matrices[a, x, None, :], matrices[b]).squeeze(1).argmax(1)
    return rows[:, :3], y.tolist(), old.tolist()
