from copy import deepcopy
from random import Random
from time import perf_counter
from autoresearch.runner import save, read, digest
from genesis11.model import adapter, state, language
from genesis11.usage import peak_bytes
from genesis19.world import jobs, begin, advance, trajectory, training
from genesis15.retention import old14, probe14
from genesis14.interaction import probe_score as score14
from .model import load, render, predict, release, ARMS, TRAIN, EVAL_STOCK, SEED, LR

RAM_LIMIT = int(10.5 * 1024 ** 3)


def memory():
    n = peak_bytes()
    if n > RAM_LIMIT:
        raise MemoryError(f"Peak working set {n} exceeds {RAM_LIMIT}")
    return n


def episode(model, tok, j):
    s, c = begin(j)
    rows = []
    for _ in range(7):
        r = predict(model, tok, c)
        outcome = advance(s, c, r["text"], r["ended"])
        rows.append(dict(**r, outcome=outcome))
        if s.ended:
            break
    return dict(
        rows=rows,
        completed=s.ended and s.confirmed,
        premature=rows[-1]["outcome"] == "premature",
    )


def probe_states():
    out = []
    for j in jobs("test"):
        steps = trajectory(j)
        for i in sorted({0, len(steps) - 1}):
            out.append(dict(job=j, step=i, chat=steps[i]["chat"]))
    return out


def probe_outcome(row, r):
    s, c = begin(row["job"])
    for m in row["chat"][2:]:
        if m["role"] == "assistant":
            advance(s, c, m["content"])
    return advance(deepcopy(s), [], r["text"], r["ended"])


def probes(model, tok, rows):
    out = []
    for row in rows:
        r = predict(model, tok, row["chat"])
        outcome = probe_outcome(row, r)
        out.append(dict(**r, outcome=outcome, world=row["job"].world, step=row["step"]))
    return out


def dev_probes():
    return [dict(job=j, step=0, chat=begin(j)[1]) for j in jobs("dev")]


def retention_check(model, tok, split):
    js = old14(split)
    res = probe14(model, tok, js)
    return dict(rows=res["rows"], seconds=res["seconds"], summary=score14(js, res))


def train(root, arm):
    import torch

    start = perf_counter()
    model, tok, size = load(arm)
    memory()
    pre = probes(model, tok, dev_probes())
    opt = torch.optim.AdamW(adapter(model).values(), lr=LR)
    pool = []
    rng = Random(SEED)
    history = []
    examples = training()
    for i, e in enumerate(examples):
        batch = [e] + ([rng.choice(pool)] if pool else [])
        opt.zero_grad(set_to_none=True)
        losses = []
        for k, x in enumerate(batch):
            model.eval()
            for m in model.modules():
                if hasattr(m, "drop") and hasattr(m, "a") and hasattr(m, "b"):
                    m.drop.train()
            torch.manual_seed(SEED + i * 10 + k)
            loss, n = language(model, tok, render(tok, x["chat"]), x["answer"] + "<|im_end|>")
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite loss")
            (loss / len(batch)).backward()
            losses.append(dict(loss=float(loss.detach()), tokens=n))
        norm = torch.nn.utils.clip_grad_norm_(adapter(model).values(), 1.0, error_if_nonfinite=True)
        opt.step()
        pool.append(e)
        history.append(dict(losses=losses, gradient=float(norm)))
        print(arm, i + 1, "/", len(examples), "loss", round(losses[0]["loss"], 3), flush=True)
        memory()
    model.eval()
    p = root / (arm + ".pt")
    temp = p.with_suffix(".tmp")
    torch.save(dict(adapter=state(model), optimizer=opt.state_dict()), temp)
    temp.replace(p)
    post = probes(model, tok, dev_probes())
    ret = retention_check(model, tok, "dev")
    out = dict(
        size=size,
        history=history,
        seconds=perf_counter() - start,
        peak_bytes=memory(),
        sha=digest(p),
        pre_dev=pre,
        development=post,
        retention_dev=ret,
    )
    del model, tok, opt
    release()
    return out


def develop(root):
    out = {}
    for arm in TRAIN:
        out[arm] = train(root, arm)
        save(root / "training.json", out)


def evaluate(root):
    from pathlib import Path
    choices = read(Path("research/GENESIS-20-choices.json"))
    out = {}
    js = jobs("test")
    pstates = probe_states()
    for arm in ARMS:
        checkpoint = root / (arm + ".pt") if arm in TRAIN else None
        if checkpoint:
            assert digest(checkpoint) == choices["hashes"][checkpoint.name]
        model, tok, size = load(arm, checkpoint)
        memory()
        t = perf_counter()
        runs = [episode(model, tok, j) for j in js]
        checks = probes(model, tok, pstates)
        ret = retention_check(model, tok, "test")
        out[arm] = dict(
            size=size,
            episodes=runs,
            probes=checks,
            retention14=ret,
            seconds=perf_counter() - t,
            peak_bytes=memory(),
        )
        save(root / "test.json", out)
        print("Evaluated", arm, "in", round(out[arm]["seconds"], 1), "s", flush=True)
        del model, tok
        release()
