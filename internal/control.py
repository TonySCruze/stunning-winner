"""Supplementary controls, run only after final scoring."""
import json
import sys
import time
from pathlib import Path

import torch
from torch.nn.functional import normalize

from replication.score import REVERSE, oracle, paired
from .fit import ARMS, CFG, SEEDS, Environment, Network, episodes, identity, sample


def feedback_audit(seed):
    data = episodes()
    gen = torch.Generator().manual_seed(50000 + seed)
    env = Environment(seed)
    eliminated = torch.zeros(12*7*7, 12, dtype=torch.long)
    def ids(rows):
        return rows[:, 0]*49 + rows[:, 1]*7 + rows[:, 2]
    out = {}
    for step in range(1, CFG["steps"]+1):
        x, group = sample(data, gen)
        eliminated.index_add_(0, ids(x), (group != env.answer(x, group)).long())
        if step in (30, 120, 480):
            remaining = (eliminated[ids(data)] == 0).sum(1)
            if int(remaining.min()) < 1:
                raise ValueError("Inconsistent environment")
            out[str(step)] = int((remaining == 1).sum())
    return out


@torch.inference_mode()
def within(net, moves):
    starts = moves[1:].argsort(1)
    a = torch.arange(1, 7)[:, None].expand_as(starts)
    states = net.transmit(net.first(starts, a))
    d = torch.arange(12)
    alt = (d[:, None] + torch.arange(1, 12)) % 12
    target = wrong = 0
    for i, b in enumerate(REVERSE):
        h = states[i]
        mu = states[torch.arange(6) != i].mean(0)
        edit = h[:, None] + (mu[alt] - mu[:, None])
        edit = normalize(edit, dim=-1) * h.norm(dim=-1)[:, None, None]
        pred = net.last(edit, torch.full_like(alt, b)).argmax(-1)
        match = pred[:, :, None] == moves[b, alt][:, None, :]
        hits = int(match.diagonal(dim1=1, dim2=2).sum())
        target += hits
        wrong += int(match.sum()) - hits
    return dict(target=target/792, wrong=wrong/7920)


def main(folder):
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    raw = json.loads((folder / "results.json").read_text())
    if [r["seed"] for r in raw["runs"]] != SEEDS:
        raise ValueError("Missing worlds")
    runs = []
    arms = (*ARMS, "initial")
    for r in raw["runs"]:
        seed = r["seed"]
        t = time.perf_counter()
        moves, _ = oracle(seed)
        row = dict(seed=seed, identified=feedback_audit(seed))
        for arm in arms:
            if arm == "initial":
                net = Network(seed, "learned")
                expected = r["initial"]["redirect"]
            else:
                net = Network(seed, arm)
                state = torch.load(folder / f"{seed}-{arm}.pt", weights_only=True)
                if state["key"] != (identity(), seed, arm) or state["step"] != CFG["steps"]:
                    raise ValueError("Unexpected checkpoint")
                net.load_state_dict(state["model"])
                expected = r[arm]["diagnostics"]["redirect"]
            row[arm] = within(net.eval(), moves)
            if row[arm]["target"] != expected:
                raise ValueError("Inconsistent intervention")
        row["seconds"] = time.perf_counter()-t
        runs.append(row)
    summary = {k: paired([r[k]["target"]-r[k]["wrong"] for r in runs]) for k in arms}
    (folder / "control.json").write_text(json.dumps(dict(runs=runs, summary=summary), indent=2))
    print(summary)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
