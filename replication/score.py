"""Independent task scorer and cross-fitted interventions for H4-R01."""
import hashlib
import itertools
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path

import torch

from .fit import ARMS, CFG, build, identity, training

REVERSE = (6, 5, 4, 3, 2, 1)


def oracle(seed):
    rng = random.Random(seed)
    eye = torch.eye(12)
    moves = torch.stack([eye] + [eye[rng.sample(range(12), 12)] for _ in range(6)])
    rows = {"single": [], "seen": [], "novel": []}
    for a, excluded in enumerate(REVERSE, 1):
        for b in range(7):
            group = "single" if not b else "novel" if b == excluded else "seen"
            labels = (moves[a] @ moves[b]).argmax(1)
            rows[group].extend((x, a, b, y) for x, y in enumerate(labels.tolist()))
    return moves.argmax(2), {k: torch.tensor(v) for k, v in rows.items()}


def audit(data, rows):
    allowed = torch.cat([rows["single"], rows["seen"]])
    if len(data) != 432 or set(map(tuple, data.tolist())) != set(map(tuple, allowed.tolist())):
        raise ValueError("Training data differ from permitted rows")
    if set(map(tuple, data[:, :3].tolist())) & set(map(tuple, rows["novel"][:, :3].tolist())):
        raise ValueError("Contaminated holdout")


def encode(net, x, a):
    h = net.location(x) + net.action(a)
    return h + net.block(h)


def finish(net, h, b):
    z = h + net.position(net.action.weight[b])
    return net.readout(z + net.block(z))


def remove(h, center, basis):
    return h - ((h - center) @ basis) @ basis.T


@torch.inference_mode()
def mechanism(net, moves):
    # Axis 0 is first action, axis 1 is destination, axis 2 is residual feature.
    starts = moves[1:].argsort(1)
    actions = torch.arange(1, 7)[:, None].expand_as(starts)
    states = encode(net, starts, actions)
    d = torch.arange(12)
    alt = (d[:, None] + torch.arange(1, 12)) % 12
    totals = {}

    def add(key, matches):
        totals.setdefault(key, []).append(float(matches.double().mean()))

    for i, b in enumerate(REVERSE):
        h = states[i]
        donors = states[torch.arange(6) != i]
        means = donors.mean(0)
        add("decode", torch.cdist(h, means).argmin(1) == d)
        y = moves[b]
        counter = y[alt]
        raw = finish(net, h, b)
        inputs = torch.stack([starts[i], actions[i], torch.full_like(d, b)], 1)
        torch.testing.assert_close(raw, net(inputs), rtol=1e-4, atol=1e-4)
        guess = raw.argmax(-1)
        add("intact", guess == y)
        add("unedited_counter", guess[:, None] == counter)
        delta = means[alt] - means[:, None]
        for name, shift in (("redirect", delta), ("redirect_control", delta.roll(137, -1))):
            changed = finish(net, h[:, None] + shift, b).argmax(-1)
            add(name, changed == counter)
        center = means.mean(0)
        mat = (means[:-1] - center).T.double()
        if torch.linalg.matrix_rank(mat) != 11:
            raise ValueError("Degenerate centroid span")
        q = torch.linalg.qr(mat, mode="reduced").Q.float()
        for name, basis in (("removed", q), ("removed_control", q.roll(137, 0))):
            add(name, finish(net, remove(h, center, basis), b).argmax(-1) == y)
        donor_guess = finish(net, donors, b).argmax(-1)
        add("same_swap", donor_guess == y)
        add("different_swap_original", donor_guess[:, alt] == y[None, :, None])
        add("different_swap_donor", donor_guess[:, alt] == counter)
    return {k: statistics.mean(v) for k, v in totals.items()}


def lookup(data, rows):
    start = time.perf_counter()
    memory = {tuple(r[:3]): r[3] for r in data.tolist()}
    scores = {k: sum(memory.get(tuple(r[:3]), 0) == r[3] for r in v.tolist())
              for k, v in rows.items()}
    return dict(correct=scores, build_and_score_seconds=time.perf_counter()-start,
                packed_bytes=data.numel(), entries=len(memory))


@torch.inference_mode()
def score(folder, seed):
    moves, rows = oracle(seed)
    data = training(seed)
    audit(data, rows)
    out = dict(seed=seed, lookup=lookup(data, rows))
    for arm in ARMS:
        path = folder / f"{seed}-{arm}.pt"
        state = torch.load(path, weights_only=True)
        if state["key"] != (identity(), seed, arm) or state["step"] != 220:
            raise ValueError("Incomplete or mismatched fit")
        net = build(seed, arm).eval()
        net.load_state_dict(state["model"])
        t = time.perf_counter()
        counts = {}
        for name, data_split in rows.items():
            logits = net(data_split[:, :3])
            if not torch.isfinite(logits).all():
                raise ArithmeticError("Nonfinite test output")
            counts[name] = int((logits.argmax(1) == data_split[:, 3]).sum())
        out[arm] = dict(correct=counts, score_seconds=time.perf_counter()-t,
                        train_seconds=state["seconds"], parameters=net.count,
                        checkpoint_bytes=path.stat().st_size,
                        sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        if arm == "staged":
            t = time.perf_counter()
            out["trained"] = mechanism(net, moves)
            out["random"] = mechanism(build(seed, arm).eval(), moves)
            out["diagnostic_seconds"] = time.perf_counter()-t
            assert abs(out["trained"]["intact"] - counts["novel"]/72) < 1e-7
    return out


def paired(values):
    if len(values) != 10:
        raise ValueError("Expected ten worlds")
    mean = statistics.mean(values)
    half = 2.262157 * statistics.stdev(values) / math.sqrt(10)
    return dict(mean=mean, low=mean-half, high=mean+half)


def summarize(runs):
    if [r["seed"] for r in runs] != CFG["seeds"]:
        raise ValueError("Missing or duplicated worlds")
    diffs = [r["staged"]["correct"]["novel"] - r["joint"]["correct"]["novel"] for r in runs]
    result = {"behavior": paired([x/72 for x in diffs])}
    result["sign_flip_p"] = sum(abs(sum(x*s for x, s in zip(diffs, signs))) >= abs(sum(diffs))
                                for signs in itertools.product([-1, 1], repeat=10))/1024
    result["acquired"] = all(sum(r[a]["correct"][k] for r in runs) >= 9*n
                             for a in ("joint", "staged") for k, n in (("single", 72), ("seen", 360)))
    result["decode_gain"] = paired([r["trained"]["decode"]-r["random"]["decode"] for r in runs])
    for name, x, y in (("redirect_gain", "redirect", "redirect_control"),
                       ("removal_loss", "removed_control", "removed")):
        result[name] = paired([r["trained"][x]-r["trained"][y] for r in runs])
    result["redirect_interaction"] = paired([
        (r["trained"]["redirect"] - r["trained"]["redirect_control"]) -
        (r["random"]["redirect"] - r["random"]["redirect_control"]) for r in runs])
    result["replicated"] = result["acquired"] and result["behavior"]["low"] > 0
    result["reuse_gates"] = result["replicated"] and all(
        result[k]["low"] > 0 for k in ("decode_gain", "redirect_gain", "redirect_interaction", "removal_loss"))
    return result


def main(folder):
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    runs = [score(folder, seed) for seed in CFG["seeds"]]
    result = dict(**identity(), scorer=hashlib.sha256(Path(__file__).read_text().encode()).hexdigest(),
                  summary=summarize(runs), runs=runs)
    (folder / "results.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result["summary"], indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
