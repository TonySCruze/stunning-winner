"""CPU-only development and frozen evaluation for GENESIS-22."""
from copy import deepcopy
from pathlib import Path
from random import Random
from time import perf_counter
from typing import Callable

from autoresearch.runner import digest, read, save
from evoroom.render import render_eye
from evoroom.vision import format_episode_history
from evoroom.world import step_episode
from genesis11.usage import peak_bytes
from genesis21.engine import retention_check
from genesis21.model import load as load_parent, runtime_info
from .prepare import curriculum_records
from .model import (
    ARMS,
    MAX_NEW_TOKENS,
    SEED,
    SYSTEM_PROMPT,
    TRAIN,
    adapter,
    classify_observation,
    loss,
    parse_response,
    predict_vision,
    release,
    state,
)
from .rooms import (
    DEV_SEEDS,
    PROTECTED_SEEDS,
    development_probes,
    build_room,
    protected_probes,
    training_examples,
    visibility_class,
)

RAM_LIMIT = int(10.5 * 1024 ** 3)
MAX_STEPS = 24
STUDY_LOCK = "GENESIS-22-budget.lock"
ProgressCallback = Callable[..., None]


def memory() -> int:
    used = peak_bytes()
    if used > RAM_LIMIT:
        raise MemoryError(f"Peak working set {used} exceeds {RAM_LIMIT}")
    return used


def _image_key(ep) -> tuple:
    return (
        ep.layout_id,
        round(ep.agent.x, 5),
        round(ep.agent.y, 5),
        round(ep.agent.z, 5),
        round(ep.agent.yaw_deg, 5),
        round(ep.agent.pitch_deg, 5),
        ep.agent.holding,
        tuple(
            (o.id, o.kind, o.color, round(o.x, 5), round(o.y, 5), round(o.z, 5), o.held, o.pressed)
            for o in ep.objects
        ),
    )


def _render(ep, cache: dict):
    key = _image_key(ep)
    if key not in cache:
        cache[key] = render_eye(ep)
    return cache[key]


def _materialize(row: dict, cache: dict) -> dict:
    return {
        **row,
        "current_image": _render(row["ep"], cache),
        "prior_images": [_render(ep, cache) for ep in row["prior_states"][-2:]],
        "episode_history": format_episode_history(row["ep"].trace),
    }


def _temporal(arm: str) -> bool:
    return arm == "spatial-three-frame"


def predict(model, tok, ep, prior_images, arm: str) -> dict:
    images = prior_images[-2:] if _temporal(arm) else []
    result = predict_vision(
        model,
        tok,
        render_eye(ep),
        ep.goal_text,
        ep.last_feedback,
        ep.agent.holding,
        max_new_tokens=MAX_NEW_TOKENS,
        system_prompt=SYSTEM_PROMPT,
        episode_history=format_episode_history(ep.trace),
        prior_images=images,
    )
    result.update(parse_response(result["text"]))
    result["observation_class"] = classify_observation(result["observation"])
    return result


def rollout(
    model,
    tok,
    seed: int,
    split: str,
    arm: str,
    progress: ProgressCallback | None = None,
) -> dict:
    ep = build_room(seed, split)
    previous_images = []
    previous_states = []
    rows = []
    repeated_rejections = 0
    recovery_successes = 0
    previous_rejected = None
    steps_to_goal = None
    for _ in range(MAX_STEPS):
        step = ep.steps + 1
        if progress:
            progress("action_started", arm=arm, seed=seed, split=split, step=step)
        img = render_eye(ep)
        prior_images = previous_images[-2:] if _temporal(arm) else []
        expected_visibility = visibility_class(ep, tuple(previous_states[-2:]))
        result = predict(
            model,
            tok,
            ep,
            prior_images,
            arm,
        )
        action = result["action"] if result["format_valid"] else "invalid"
        outcome = step_episode(
            ep,
            action,
            meta={
                "actor": "model",
                "model_arm": arm,
                "response": result["text"],
                "format_valid": result["format_valid"],
                "observation": result["observation"],
                "next": result["next"],
            },
        )
        if outcome["state"]["goal_met"] and steps_to_goal is None:
            steps_to_goal = ep.steps
        if progress:
            progress(
                "action_finished",
                arm=arm,
                seed=seed,
                split=split,
                step=step,
                action=action,
                accepted=outcome["ok"],
                goal_met=outcome["state"]["goal_met"],
            )
        if not outcome["ok"]:
            if previous_rejected == action:
                repeated_rejections += 1
            previous_rejected = action
        else:
            if previous_rejected is not None and action != previous_rejected:
                recovery_successes += 1
            previous_rejected = None
        rows.append({
            "step": ep.steps,
            "text": result["text"],
            "format_valid": result["format_valid"],
            "action": action,
            "ok": outcome["ok"],
            "feedback": outcome["feedback"],
            "goal_met": outcome["state"]["goal_met"],
            "expected_visibility": expected_visibility,
            "reported_visibility": result["observation_class"],
            "report_correct": expected_visibility == result["observation_class"],
            "image_count": result["image_count"],
            "input_tokens": result["inputs"],
            "output_tokens": result["tokens"],
        })
        previous_states.append(deepcopy(ep))
        previous_images.append(img)
        previous_images = previous_images[-2:]
        if ep.done:
            break
    return {
        "seed": seed,
        "split": split,
        "steps": ep.steps,
        "completed": ep.done and ep.success,
        "goal_met": any(row["goal_met"] for row in rows),
        "invalid_responses": sum(not row["format_valid"] for row in rows),
        "rejected_actions": sum(not row["ok"] for row in rows),
        "repeated_rejected_actions": repeated_rejections,
        "recovery_successes": recovery_successes,
        "steps_to_goal": steps_to_goal,
        "reports_correct": sum(row["report_correct"] for row in rows),
        "reports_total": len(rows),
        "rows": rows,
    }


def probe(
    model,
    tok,
    row: dict,
    arm: str,
    cache: dict | None = None,
    progress: ProgressCallback | None = None,
) -> dict:
    cache = cache if cache is not None else {}
    item = _materialize(row, cache)
    if progress:
        progress(
            "probe_started",
            arm=arm,
            seed=row["seed"],
            split=row["split"],
            step=item["ep"].steps,
        )
    result = predict(
        model,
        tok,
        item["ep"],
        item["prior_images"],
        arm,
    )
    expected_visibility = visibility_class(item["ep"], item["prior_states"])
    output = {
        "seed": row["seed"],
        "split": row["split"],
        "step": item["ep"].steps,
        "expected_action": row["answer"],
        "action": result["action"],
        "action_correct": result["action"] == row["answer"],
        "format_valid": result["format_valid"],
        "response": result["text"],
        "expected_visibility": expected_visibility,
        "reported_visibility": result["observation_class"],
        "report_correct": result["observation_class"] == expected_visibility,
        "image_count": result["image_count"],
        "input_tokens": result["inputs"],
        "output_tokens": result["tokens"],
    }
    if progress:
        progress(
            "probe_finished",
            arm=arm,
            seed=row["seed"],
            split=row["split"],
            format_valid=output["format_valid"],
            action=output["action"],
            report_class=output["reported_visibility"],
        )
    return output


def evaluate_development(model, tok, arm: str) -> dict:
    cache = {}
    probes = [probe(model, tok, row, arm, cache) for row in development_probes()]
    rollouts = [rollout(model, tok, seed, "dev", arm) for seed in DEV_SEEDS]
    return {
        "probes": probes,
        "rollouts": rollouts,
        "completed": sum(row["completed"] for row in rollouts),
        "invalid_responses": sum(row["invalid_responses"] for row in rollouts),
        "repeated_rejected_actions": sum(row["repeated_rejected_actions"] for row in rollouts),
        "probe_actions_correct": sum(row["action_correct"] for row in probes),
        "probe_reports_correct": sum(row["report_correct"] for row in probes),
    }


def evaluate_retention(model, tok, split: str) -> dict:
    result = retention_check(model, tok, split)
    return {
        "rows": result["rows"],
        "seconds": result["seconds"],
        "summary": result["summary"],
    }


def evaluate_arm(model, tok, arm: str, probes: list[dict], seeds: tuple[int, ...]) -> dict:
    cache = {}
    probe_rows = [probe(model, tok, row, arm, cache) for row in probes]
    episodes = [rollout(model, tok, seed, "protected", arm) for seed in seeds]
    return {
        "probes": probe_rows,
        "episodes": episodes,
        "completed": sum(row["completed"] for row in episodes),
        "invalid_responses": sum(row["invalid_responses"] for row in episodes),
        "repeated_rejected_actions": sum(row["repeated_rejected_actions"] for row in episodes),
        "probe_actions_correct": sum(row["action_correct"] for row in probe_rows),
        "probe_reports_correct": sum(row["report_correct"] for row in probe_rows),
    }


def _materialize_examples() -> list[dict]:
    rows = training_examples()
    cache = {}
    return [_materialize(row, cache) for row in rows]


def train(
    root: Path,
    arm: str,
    examples: list[dict],
    device: str = "cpu",
) -> dict:
    import torch

    if arm not in TRAIN:
        raise ValueError(f"Unknown GENESIS-22 train arm: {arm}")
    start = perf_counter()
    model, tok, size = load_parent("08-lineage-base", device=device)
    memory()
    optimizer = torch.optim.AdamW(adapter(model).values(), lr=1e-4)
    rng = Random(SEED)
    pool = []
    history = []
    for index, example in enumerate(examples):
        batch = [example]
        if pool:
            batch.append(rng.choice(pool))
        optimizer.zero_grad(set_to_none=True)
        losses = []
        for part, item in enumerate(batch):
            model.eval()
            for module in model.modules():
                if hasattr(module, "drop") and hasattr(module, "a") and hasattr(module, "b"):
                    module.drop.train()
            torch.manual_seed(SEED + index * 13 + part)
            prior = item["prior_images"] if _temporal(arm) else []
            result = loss(
                model,
                tok,
                item["current_image"],
                item["ep"].goal_text,
                item["ep"].last_feedback,
                item["ep"].agent.holding,
                item["response"],
                prior_images=prior,
                episode_history=item["episode_history"],
            )
            value, tokens, visual_tokens = result
            if not torch.isfinite(value):
                raise ValueError("Nonfinite GENESIS-22 training loss")
            (value / len(batch)).backward()
            losses.append({
                "loss": float(value.detach()),
                "tokens": tokens,
                "visual_tokens": visual_tokens,
                "image_count": len(prior) + 1,
                "action": item["answer"],
                "recovery": item["recovery"],
                "visibility": visibility_class(item["ep"], item["prior_states"]),
            })
        gradient = torch.nn.utils.clip_grad_norm_(
            adapter(model).values(), 1.0, error_if_nonfinite=True
        )
        optimizer.step()
        pool.append(example)
        history.append({"losses": losses, "gradient": float(gradient)})
        print(
            arm,
            index + 1,
            "/",
            len(examples),
            "action=",
            example["answer"],
            "loss=",
            round(losses[0]["loss"], 3),
            flush=True,
        )
        memory()
    model.eval()
    checkpoint = root / f"{arm}.pt"
    temporary = checkpoint.with_suffix(".tmp")
    torch.save({
        "adapter": state(model),
        "optimizer": optimizer.state_dict(),
        "arm": arm,
        "seed": SEED,
    }, temporary)
    temporary.replace(checkpoint)
    development = evaluate_development(model, tok, arm)
    retention_dev = evaluate_retention(model, tok, "dev")
    result = {
        "size": size,
        "runtime": runtime_info(model),
        "history": history,
        "exposures": sum(len(row["losses"]) for row in history),
        "seconds": perf_counter() - start,
        "peak_bytes": memory(),
        "sha": digest(checkpoint),
        "development": development,
        "retention_dev": retention_dev,
    }
    del model, tok, optimizer
    release()
    return result


def develop(root: Path, device: str = "cpu") -> None:
    root.mkdir(parents=True, exist_ok=True)
    records = curriculum_records()
    save(root / "training-examples.json", records)
    examples = _materialize_examples()
    baseline, tok, size = load_parent("08-lineage-base", device=device)
    memory()
    base_dev = evaluate_development(baseline, tok, "lineage-base")
    base_retention = evaluate_retention(baseline, tok, "dev")
    del baseline, tok
    release()
    save(root / "baseline-dev.json", {
        "size": size,
        "development": base_dev,
        "retention_dev": base_retention,
    })
    results = {}
    for arm in TRAIN:
        results[arm] = train(root, arm, examples, device=device)
        save(root / "training.json", results)


def evaluate(root: Path, device: str = "cpu") -> None:
    choices = read(Path("research/GENESIS-22-choices.json"))
    probes = protected_probes()
    output = {}
    for arm in ARMS:
        checkpoint = root / f"{arm}.pt" if arm in TRAIN else None
        if checkpoint is not None:
            expected = choices["hashes"].get(checkpoint.name)
            if expected is None or digest(checkpoint) != expected:
                raise ValueError(f"GENESIS-22 checkpoint hash mismatch: {checkpoint}")
            model, tok, size = load_parent("08-lineage-base", checkpoint, device=device)
        else:
            model, tok, size = load_parent("08-lineage-base", device=device)
        memory()
        start = perf_counter()
        evaluation = evaluate_arm(model, tok, arm, probes, PROTECTED_SEEDS)
        retention = evaluate_retention(model, tok, "test")
        output[arm] = {
            **evaluation,
            "size": size,
            "runtime": runtime_info(model),
            "retention14": retention,
            "seconds": perf_counter() - start,
            "peak_bytes": memory(),
        }
        save(root / "test.json", output)
        print("Evaluated", arm, "in", round(output[arm]["seconds"], 1), "s", flush=True)
        del model, tok
        release()
