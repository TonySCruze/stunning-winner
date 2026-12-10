"""Run a fixed paired study and resume at the last complete checkpoint."""
import argparse
import hashlib
import json
import platform
import time
from pathlib import Path
import torch
from .evaluation import evaluate
from .models import Predictor
from .world import examples, world


def digest():
    h = hashlib.sha256()
    for path in sorted(Path(__file__).parent.glob("*.py")):
        h.update(path.name.encode())
        h.update(path.read_text(encoding="utf8").encode())
    return h.hexdigest()


def save(path, state):
    tmp = path.with_suffix(".tmp")
    torch.save(state, tmp)
    tmp.replace(path)


def train(cfg, seed, arm, path, stop=None):
    torch.manual_seed(seed)
    model = Predictor(arm, cfg["capacity"])
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["learning_rate"])
    table = world(seed)
    single = examples(table, "single")
    mixed = tuple(torch.cat(t) for t in zip(single, examples(table, "seen")))
    start, elapsed = 0, 0.0
    identity = (cfg, seed, arm, digest(), str(torch.__version__))
    if path.exists():
        state = torch.load(path, map_location="cpu", weights_only=True)
        if state["identity"] != identity:
            raise ValueError("Checkpoint mismatch. Use a fresh run directory.")
        model.load_state_dict(state["model"])
        opt.load_state_dict(state["optimizer"])
        torch.set_rng_state(state["rng"])
        start, elapsed = state["step"], state["seconds"]
    end = cfg["primitive_steps"] + cfg["mixed_steps"]
    target = end if stop is None else stop
    if not start <= target <= end:
        raise ValueError("Invalid step")
    clock = time.perf_counter()
    for step in range(start + 1, target + 1):
        x, y = single if step <= cfg["primitive_steps"] else mixed
        ids = torch.randint(len(y), (cfg["batch"],))
        opt.zero_grad(set_to_none=True)
        loss = torch.nn.functional.cross_entropy(model(x[ids]), y[ids])
        if not torch.isfinite(loss):
            raise ArithmeticError("Nonfinite loss")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        opt.step()
        if step % cfg["checkpoint_interval"] == 0 or step == target:
            elapsed += time.perf_counter() - clock
            save(path, dict(identity=identity, model=model.state_dict(),
                            optimizer=opt.state_dict(), rng=torch.get_rng_state(),
                            step=step, seconds=elapsed))
            clock = time.perf_counter()
    return model, elapsed


def run(cfg, folder):
    folder.mkdir(parents=True, exist_ok=True)
    if not 1 <= cfg["threads"] <= 4:
        raise ValueError("Use 1 to 4 CPU threads")
    torch.set_num_threads(cfg["threads"])
    torch.use_deterministic_algorithms(True)
    manifest = dict(config=cfg, code_sha256=digest(), torch=str(torch.__version__),
                    python=platform.python_version(), device="cpu")
    meta = folder / "manifest.json"
    if meta.exists() and json.loads(meta.read_text()) != manifest:
        raise ValueError("Run manifest mismatch")
    meta.write_text(json.dumps(manifest, indent=2))
    ledger = folder / "events.jsonl"
    results = []
    for i, seed in enumerate(cfg["seeds"]):
        arms = ("joint", "staged") if i % 2 == 0 else ("staged", "joint")
        for arm in arms:
            path = folder / f"{seed}-{arm}.pt"
            record = dict(seed=seed, arm=arm)
            try:
                model, seconds = train(cfg, seed, arm, path)
                record.update(parameters=model.count, train_seconds=seconds,
                              checkpoint_bytes=path.stat().st_size,
                              scores=evaluate(model, world(seed)))
                results.append(record)
                print(seed, arm, record["scores"]["novel"], flush=True)
            except Exception as exc:
                record["error"] = repr(exc)
                raise
            finally:
                with ledger.open("a") as f:
                    f.write(json.dumps(record) + "\n")
    report = folder / "results.json"
    report.write_text(json.dumps(dict(**manifest, runs=results), indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--config", type=Path, default=Path("configs/pilot.json"))
    args = parser.parse_args()
    run(json.loads(args.config.read_text()), args.folder)
