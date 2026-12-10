"""Resumable episode records and deterministic chosen-action replay."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from adaptation.fit import filehash
from plasticity.study import settings
from .prepare import DEV, TEST, SINGLE, COMBO, ARMS
from .task import parent, probe, update
from .evaluate import evaluate

LOCK = Path("research/H4-P03-choices.json")


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    contents = json.dumps(data, allow_nan=False, indent=2)
    if path.exists():
        if read(path) != data:
            raise ValueError(f"Different record at {path}")
        return
    tmp = path.with_suffix(".tmp")
    tmp.write_text(contents)
    tmp.replace(path)


def records(folder, seeds):
    return [read(folder/f"{s}-{k}.json") for s in seeds
            for k in (SINGLE if s in DEV else SINGLE + COMBO)]


def world(job):
    folder, seed, phase = job
    settings()
    source, digest, seconds = parent(folder, seed)
    choices = None if seed in DEV else read(LOCK)["choices"]
    for kind in SINGLE if seed in DEV else SINGLE + COMBO:
        key = f"{seed}-{kind}"
        path = folder/f"{key}.json"
        start = time.perf_counter()
        x, link, batches = probe(seed, source, kind)
        meta = dict(seed=seed, kind=kind, parent=digest, features=x,
                    code={name: filehash(Path(__file__).with_name(name+".py"))
                          for name in ("task", "prepare", "evaluate", "study")})
        arms = list(ARMS)
        if choices:
            d = choices[key]
            if d["parent"] != digest or d["features"] != x:
                raise ValueError("Choice mismatch")
            arms.insert(0, arms.pop(arms.index(d["action"])))
        old = read(path) if path.exists() else None
        if old is not None:
            if old["meta"] != meta or set(old["results"]) != set(arms):
                raise ValueError("Stale episode")
            if phase != "verify":
                continue
        row = dict(meta=meta, pretrain_seconds=seconds, probe_seconds=time.perf_counter()-start,
                   results={})
        for arm in arms[:1] if phase == "verify" else arms:
            t = time.perf_counter()
            net, result = update(seed, source, link, batches, arm)
            elapsed = time.perf_counter()-t
            result.update(evaluate(net, seed, kind, arm))
            if phase == "verify" and any(old["results"][arm][k] != v for k, v in result.items()):
                raise ValueError(f"Replay failed {key}")
            row["results"][arm] = dict(**result, seconds=elapsed)
            del net
        if phase != "verify":
            write(path, row)
    return seed


def logged(job):
    try:
        return world(job)
    except Exception as exc:
        folder, seed, phase = job
        with (folder/f"{seed}-errors.jsonl").open("a") as f:
            f.write(json.dumps([phase, repr(exc)])+"\n")
        raise


if __name__ == "__main__":
    folder, phase = Path(sys.argv[1]), sys.argv[2]
    seeds = {"dev": DEV, "test": TEST, "verify": TEST}[phase]
    with ProcessPoolExecutor(max_workers=2) as pool:
        for s in pool.map(logged, [(folder, s, phase) for s in seeds]):
            print(phase, s, flush=True)
