"""Post-training scoring only. Never called by the learner."""
import hashlib
import json
import statistics
import sys
import time
from pathlib import Path

import torch
from torch.nn.functional import normalize

from replication.score import REVERSE, oracle, paired
from .fit import ARMS, CFG, SEEDS, Network, episodes, identity


def audit(rows):
    data = episodes()
    if data.shape != (360, 3) or set(map(tuple, data.tolist())) != set(
            map(tuple, rows["seen"][:, :3].tolist())):
        raise ValueError("Training episodes disagree with independent split")


def decode(states):
    # Reference centroids are recomputed excluding the entire query fold.
    groups, classes, _ = states.shape
    centroids = (states.sum(0, keepdim=True) - states) / (groups-1)
    predicted = torch.cdist(states.double(), centroids.double()).argmin(-1)
    return float((predicted == torch.arange(classes)).double().mean())


def geometry(states):
    centered = states.double() - states.double().mean((0, 1))
    between = centered.mean(0).square().sum() * len(states)
    return dict(destination=decode(states), action=decode(states.transpose(0, 1)),
                share=float(between / centered.square().sum()))


@torch.inference_mode()
def probe(net, moves):
    starts = moves[1:].argsort(1)
    actions = torch.arange(1, 7)[:, None].expand_as(starts)
    before = net.first(starts, actions)
    after = net.transmit(before)
    d = torch.arange(12)
    alt = (d[:, None] + torch.arange(1, 12)) % 12
    totals = dict(intact=0, redirect=0, shifted=0)
    for i, b in enumerate(REVERSE):
        h = after[i]
        means = after[torch.arange(6) != i].mean(0)
        diff = means[alt] - means[:, None]
        idx = torch.full_like(d, b)
        inputs = torch.stack([starts[i], actions[i], idx], 1)
        raw = net.last(h, idx)
        torch.testing.assert_close(raw, net(inputs), rtol=1e-4, atol=1e-4)
        totals["intact"] += int((raw.argmax(1) == moves[b]).sum())
        for key, delta in (("redirect", diff), ("shifted", diff.roll(137, -1))):
            edited = normalize(h[:, None] + delta, dim=-1) * h.norm(dim=-1)[:, None, None]
            guess = net.last(edited, idx[:, None]).argmax(-1)
            totals[key] += int((guess == moves[b, alt]).sum())
    return dict(before=geometry(before), after=geometry(after),
                intact=totals["intact"]/72, redirect=totals["redirect"]/792,
                shifted=totals["shifted"]/792)


@torch.inference_mode()
def evaluate(net, rows):
    result = {}
    for name, row in rows.items():
        logits = net(row[:, :3])
        if not torch.isfinite(logits).all():
            raise ArithmeticError("Nonfinite predictions")
        result[name] = int((logits.argmax(1) == row[:, 3]).sum())
    return result


@torch.inference_mode()
def score(folder, seed):
    moves, rows = oracle(seed)
    audit(rows)
    out = dict(seed=seed)
    for arm in ARMS:
        path = folder / f"{seed}-{arm}.pt"
        checkpoint = torch.load(path, weights_only=True, map_location="cpu")
        if checkpoint["key"] != (identity(), seed, arm) or checkpoint["step"] != CFG["steps"]:
            raise ValueError("Mismatched checkpoint")
        net = Network(seed, arm).eval()
        net.load_state_dict(checkpoint["model"])
        t = time.perf_counter()
        scores = evaluate(net, rows)
        score_time = time.perf_counter() - t
        t = time.perf_counter()
        diagnostics = probe(net, moves)
        if diagnostics["intact"] != scores["novel"]/72:
            raise ValueError("Probe and inference disagree")
        if arm == "learned":
            initial = Network(seed, arm).eval()
            out["initial"] = probe(initial, moves)
            out["reset"] = evaluate_reset(net, initial, rows)
        elif arm == "fixed":
            initial = Network(seed, arm)
            for p, q in ((net.down, initial.down), (net.up, initial.up)):
                if not torch.equal(p, q):
                    raise ValueError("Frozen matrix changed")
        out[arm] = dict(correct=scores, diagnostics=diagnostics, parameters=net.count,
                        trainable=sum(p.numel() for p in net.parameters() if p.requires_grad),
                        seconds=checkpoint["seconds"], score_seconds=score_time,
                        diagnostic_seconds=time.perf_counter()-t, bytes=path.stat().st_size,
                        sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    return out


def evaluate_reset(net, initial, rows):
    # Leave the scored network and its checkpoint unchanged.
    x = rows["novel"]
    h = net.first(x[:, 0], x[:, 1])
    logits = net.last(initial.transmit(h), x[:, 2])
    return int((logits.argmax(1) == x[:, 3]).sum())


def summarize(runs):
    if [r["seed"] for r in runs] != SEEDS:
        raise ValueError("Incomplete or duplicated worlds")
    def novel(r, arm="learned"):
        return r[arm]["correct"]["novel"]/72

    def diagnostic(r):
        return r["learned"]["diagnostics"]

    means = {a: {k: statistics.mean(r[a]["correct"][k]/n for r in runs)
                 for k, n in (("single", 72), ("seen", 360), ("novel", 72))} for a in ARMS}
    comparisons = {a: paired([novel(r)-novel(r, a) for r in runs]) for a in ARMS[:-1]}
    tests = dict(chance=paired([novel(r)-1/12 for r in runs]),
                 decode=paired([diagnostic(r)["after"]["destination"] -
                                r["initial"]["after"]["destination"] for r in runs]),
                 redirect=paired([diagnostic(r)["redirect"]-diagnostic(r)["shifted"] for r in runs]),
                 reset=paired([novel(r)-r["reset"]/72 for r in runs]))
    refinement = {k: paired([diagnostic(r)["after"][k]-diagnostic(r)["before"][k]
                             for r in runs]) for k in ("destination", "share")}
    def positive(table):
        return all(v["low"] > 0 for v in table.values())

    acquired = means["learned"]["seen"] >= .9
    useful = acquired and positive(tests)
    return dict(means=means, learned_minus_control=comparisons, internal_tests=tests,
                refinement=refinement, useful=useful, refined=useful and positive(refinement),
                superior=acquired and positive(comparisons) and
                means["learned"]["seen"] >= means["staged"]["seen"]-.03)


def main(folder):
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    missing = [f"{s}-{a}" for s in SEEDS for a in ARMS if not (folder/f"{s}-{a}.pt").exists()]
    if missing:
        raise ValueError(f"Missing fits: {missing}")
    runs = [score(folder, seed) for seed in SEEDS]
    record = dict(**identity(), scorer=hashlib.sha256(Path(__file__).read_text().encode()).hexdigest(),
                  summary=summarize(runs), runs=runs)
    (folder / "results.json").write_text(json.dumps(record, indent=2, allow_nan=False))
    print(json.dumps(record["summary"], indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
