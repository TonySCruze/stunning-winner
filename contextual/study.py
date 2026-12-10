"""Isolated fits and replay from immutable parents."""
import hashlib
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import torch
from combined.study import read, write
from combined.task import trials
from plasticity.study import settings
from plasticity.task import Episode, adapt
from .prepare import DEV, TEST, LOCK, RATES, parent
from .task import Routes, train
from .evaluate import cases, predict, counts


def run(seed, source, kind, rate):
    link, batches = trials(seed, kind)
    inputs, y, old = cases(seed)
    results = {}
    for arm in (["genuine"] if seed in DEV else ["genuine", "freeze", "rule"]):
        start = time.perf_counter()
        if arm == "genuine":
            net = Routes(seed, source, link)
            train(net, batches, rate)
            if any(not torch.equal(v, net.state_dict()[k]) for k, v in source.items()):
                raise ValueError("Parent path changed")
        else:
            action = "channel" if arm == "rule" and kind == "IDC" else "freeze"
            net = Episode(seed, source, link, action)
            adapt(net, action, batches)
        elapsed = time.perf_counter() - start
        h = hashlib.sha256()
        for p in net.parameters():
            h.update(p.detach().contiguous().numpy().tobytes())
        current = predict(net.eval(), inputs)
        net.link = (torch.arange(16), torch.arange(16), torch.ones(16))
        for name in (["genuine", "sham"] if arm == "genuine" and seed in TEST else [arm]):
            returned = predict(net, inputs, name == "sham" if arm == "genuine" else None)
            results[name] = dict(current=current, returned=returned, sha256=h.hexdigest(),
                                 seconds=elapsed if name != "sham" else 0., total=net.count,
                                 active=sum(p.numel() for p in net.parameters() if p.requires_grad),
                                 **counts(current, returned, y, old))
    return results


def roster(seed):
    if seed in DEV:
        return [("ID", r) for r in RATES]
    if seed not in TEST:
        raise ValueError(seed)
    rate = read(LOCK)["rate"]
    if rate not in RATES:
        raise ValueError(rate)
    return [(k, rate) for k in ("ID", "IDC")]


def records(root, seeds):
    return [read(root/f"{s}-{k}-{r}.json") for s in seeds for k, r in roster(s)]


def worker(job):
    root, seed, phase = job
    settings()
    source, digest, seconds, size = parent(root, seed)
    for kind, rate in roster(seed):
        path = root/f"{seed}-{kind}-{rate}.json"
        meta = dict(seed=seed, kind=kind, rate=rate, parent=digest,
                    parent_seconds=seconds, parent_bytes=size)
        if path.exists() or phase == "verify":
            row = read(path)
            if row["meta"] != meta:
                raise ValueError("Stale episode")
            if phase != "verify":
                continue
        results = run(seed, source, kind, rate)
        if phase == "verify":
            for arm, data in results.items():
                data["seconds"] = row["results"][arm]["seconds"]
            if results != row["results"]:
                raise ValueError(f"Replay mismatch {path}")
        else:
            write(path, dict(meta=meta, results=results))
    return seed


if __name__ == "__main__":
    root, phase = Path(sys.argv[1]), sys.argv[2]
    seeds = {"dev": DEV, "test": TEST, "verify": [*DEV, *TEST]}[phase]
    with ProcessPoolExecutor(max_workers=2) as pool:
        for seed in pool.map(worker, [(root, s, phase) for s in seeds]):
            print(phase, seed, flush=True)
