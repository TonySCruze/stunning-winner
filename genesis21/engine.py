from copy import deepcopy
from pathlib import Path
from random import Random
from time import perf_counter
from autoresearch.runner import save, read, digest
from genesis11.usage import peak_bytes
from genesis15.retention import old14, probe14
from genesis14.interaction import probe_score as score14
from evoroom.world import step_episode, parse_action, save_replay
from evoroom.render import render_eye
from .rooms import build_room, training_examples, probe_states, DEV_ROOMS, EVAL_ROOMS, MAX_STEPS
from .model import (
    load,
    adapter,
    state,
    language_vision,
    predict_vision,
    release,
    runtime_info,
    ARMS,
    TRAIN,
    SEED,
    LR,
)

RAM_LIMIT = int(10.5 * 1024 ** 3)
REPLAY_VIEW_DIR = Path("runs/evoroom-replays")


def memory():
    n = peak_bytes()
    if n > RAM_LIMIT:
        raise MemoryError(f"Peak working set {n} exceeds {RAM_LIMIT}")
    return n


def rollout(model, tok, room_id: str, save_to: Path | None = None):
    ep = build_room(room_id)
    rows = []
    for _ in range(MAX_STEPS):
        img = render_eye(ep)
        r = predict_vision(model, tok, img, ep.goal_text, ep.last_feedback, ep.agent.holding)
        action, _ = parse_action(r["text"])
        res = step_episode(ep, r["text"], meta=dict(tokens=r["tokens"], visual_tokens=r["visual_tokens"]))
        rows.append(dict(
            text=r["text"],
            action=action,
            ok=res["ok"],
            feedback=res["feedback"],
            tokens=r["tokens"],
            visual_tokens=r["visual_tokens"],
            goal_met=res["state"]["goal_met"],
        ))
        if ep.done:
            break
    if save_to is not None and ep.split != "protected":
        save_replay(ep, save_to)
    return dict(
        room_id=room_id,
        split=ep.split,
        rows=rows,
        steps=ep.steps,
        completed=ep.done and ep.success,
        goal_met=any(r["goal_met"] for r in rows),
        invalid_actions=sum(r["action"] == "invalid" for r in rows),
    )


def eval_probes(model, tok, states):
    out = []
    for row in states:
        ep = row["ep"]
        img = render_eye(ep)
        r = predict_vision(model, tok, img, ep.goal_text, ep.last_feedback, ep.agent.holding)
        action, _ = parse_action(r["text"])
        out.append(dict(
            room_id=row["room_id"],
            split=row["split"],
            step=ep.steps,
            expected=row["answer"],
            predicted=action,
            text=r["text"],
            correct=action == row["answer"],
            valid=action != "invalid",
            tokens=r["tokens"],
            visual_tokens=r["visual_tokens"],
        ))
    return out


def retention_check(model, tok, split):
    if hasattr(model.model, "rope_deltas"):
        model.model.rope_deltas = None
    js = old14(split)
    res = probe14(model, tok, js)
    return dict(rows=res["rows"], seconds=res["seconds"], summary=score14(js, res))


def train(root, arm, device: str = "cpu"):
    import torch

    start = perf_counter()
    model, tok, size = load(arm, device=device)
    memory()
    dev_states = probe_states(DEV_ROOMS)
    pre_dev = eval_probes(model, tok, dev_states)
    opt = torch.optim.AdamW(adapter(model).values(), lr=LR)
    examples = training_examples()
    # Pre-render practice frames deterministically once per arm
    imgs = [render_eye(e["ep"]) for e in examples]
    pool = []
    rng = Random(SEED)
    history = []
    for i, (e, img) in enumerate(zip(examples, imgs)):
        batch = [(e, img)] + ([rng.choice(pool)] if pool else [])
        opt.zero_grad(set_to_none=True)
        losses = []
        for k, (x, im) in enumerate(batch):
            model.eval()
            for m in model.modules():
                if hasattr(m, "drop") and hasattr(m, "a") and hasattr(m, "b"):
                    m.drop.train()
            torch.manual_seed(SEED + i * 10 + k)
            ep = x["ep"]
            loss, n, vt = language_vision(
                model, tok, im, ep.goal_text, ep.last_feedback, ep.agent.holding, x["answer"]
            )
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite loss")
            (loss / len(batch)).backward()
            losses.append(dict(loss=float(loss.detach()), tokens=n, visual_tokens=vt, answer=x["answer"]))
        norm = torch.nn.utils.clip_grad_norm_(adapter(model).values(), 1.0, error_if_nonfinite=True)
        opt.step()
        pool.append((e, img))
        history.append(dict(losses=losses, gradient=float(norm)))
        print(arm, i + 1, "/", len(examples), "ans=", e["answer"], "loss=", round(losses[0]["loss"], 3), flush=True)
        memory()
    model.eval()
    p = root / (arm + ".pt")
    tmp = p.with_suffix(".tmp")
    torch.save(dict(adapter=state(model), optimizer=opt.state_dict()), tmp)
    tmp.replace(p)
    post_dev = eval_probes(model, tok, dev_states)
    dev_roll = rollout(model, tok, DEV_ROOMS[0], save_to=REPLAY_VIEW_DIR)
    ret_dev = retention_check(model, tok, "dev")
    out = dict(
        size=size,
        runtime=runtime_info(model),
        history=history,
        seconds=perf_counter() - start,
        peak_bytes=memory(),
        sha=digest(p),
        pre_dev=pre_dev,
        development=post_dev,
        dev_rollout=dev_roll,
        retention_dev=ret_dev,
    )
    del model, tok, opt
    release()
    return out


def develop(root, device: str = "cpu"):
    out = {}
    for arm in TRAIN:
        out[arm] = train(root, arm, device=device)
        save(root / "training.json", out)


def evaluate(root, device: str = "cpu"):
    choices = read(Path("research/GENESIS-21-choices.json"))
    out = {}
    pstates = probe_states(EVAL_ROOMS)
    for arm in ARMS:
        checkpoint = root / (arm + ".pt") if arm in TRAIN else None
        if checkpoint:
            assert digest(checkpoint) == choices["hashes"][checkpoint.name]
        model, tok, size = load(arm, checkpoint, device=device)
        memory()
        t = perf_counter()
        view_dir = REPLAY_VIEW_DIR if arm in TRAIN else None
        episodes = [rollout(model, tok, rid, save_to=view_dir) for rid in EVAL_ROOMS]
        probes = eval_probes(model, tok, pstates)
        ret = retention_check(model, tok, "test")
        out[arm] = dict(
            size=size,
            runtime=runtime_info(model),
            episodes=episodes,
            probes=probes,
            retention14=ret,
            seconds=perf_counter() - t,
            peak_bytes=memory(),
        )
        save(root / "test.json", out)
        print("Evaluated", arm, "in", round(out[arm]["seconds"], 1), "s", flush=True)
        del model, tok
        release()
