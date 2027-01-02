"""T4 development and protected evaluation for GENESIS-24."""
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
from genesis21.model import (
    adapter,
    load as load_parent,
    release as release_parent,
    runtime_info,
    state,
)
from genesis22.model import (
    MAX_NEW_TOKENS,
    SYSTEM_PROMPT,
    classify_observation,
    loss,
    parse_response,
    predict_vision,
)
from .prepare import PARENT, curriculum_records
from .rooms import (
    DEV_SEEDS,
    MAX_STEPS,
    PROTECTED_SEEDS,
    SEED,
    development_probes,
    protected_probes,
    training_examples,
    visibility_class,
)

ARMS = ("research-baseline", "genesis21-parent", "search-trained")
TRAIN = ("search-trained",)
RAM_LIMIT = int(10.5 * 1024 ** 3)
VRAM_LIMIT = int(13.0 * 1024 ** 3)
ProgressCallback = Callable[..., None]


def require_t4() -> None:
    import torch

    if not torch.cuda.is_available():
        raise RuntimeError("GENESIS-24 requires the connected CUDA T4 runtime")
    properties = torch.cuda.get_device_properties(0)
    if "T4" not in properties.name or properties.total_memory < 14 * 1024 ** 3:
        raise RuntimeError(
            f"GENESIS-24 requires a Tesla T4 with at least 14 GiB VRAM; "
            f"found {properties.name} with {properties.total_memory} bytes"
        )


def memory() -> dict:
    import torch

    host = peak_bytes()
    if host > RAM_LIMIT:
        raise MemoryError(f"Host working set {host} exceeds {RAM_LIMIT}")
    if torch.cuda.is_available():
        torch.cuda.synchronize()
        reserved = torch.cuda.max_memory_reserved()
        if reserved > VRAM_LIMIT:
            raise MemoryError(f"CUDA reserved memory {reserved} exceeds {VRAM_LIMIT}")
    else:
        reserved = 0
    return {"host_peak_bytes": host, "cuda_peak_reserved_bytes": reserved}


def release(device: str) -> None:
    import torch

    release_parent()
    if str(device).startswith("cuda"):
        torch.cuda.empty_cache()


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
            (
                obj.id,
                obj.kind,
                obj.color,
                round(obj.x, 5),
                round(obj.y, 5),
                round(obj.z, 5),
                obj.held,
                obj.pressed,
            )
            for obj in ep.objects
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


def predict(model, tok, ep, prior_images: list, arm: str) -> dict:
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
        prior_images=prior_images[-2:],
    )
    result.update(parse_response(result["text"]))
    result["observation_class"] = classify_observation(result["observation"])
    result["arm"] = arm
    return result


def rollout(
    model,
    tok,
    seed: int,
    split: str,
    arm: str,
    progress: ProgressCallback | None = None,
) -> dict:
    from .rooms import build_room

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
        image = render_eye(ep)
        result = predict(model, tok, ep, previous_images, arm)
        action = result["action"] if result["format_valid"] else "invalid"
        expected_visibility = visibility_class(ep, tuple(previous_states[-2:]))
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
        previous_images.append(image)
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


def probe(model, tok, row: dict, arm: str, cache: dict | None = None) -> dict:
    cache = cache if cache is not None else {}
    item = _materialize(row, cache)
    result = predict(
        model,
        tok,
        item["ep"],
        item["prior_images"],
        arm,
    )
    expected_visibility = visibility_class(item["ep"], item["prior_states"])
    return {
        "seed": row["seed"],
        "split": row["split"],
        "stage": row["stage"],
        "expected_action": row["answer"],
        "action": result["action"],
        "action_correct": result["action"] == row["answer"],
        "scan_action": result["action"] in ("turn_left", "turn_right"),
        "format_valid": result["format_valid"],
        "response": result["text"],
        "expected_visibility": expected_visibility,
        "reported_visibility": result["observation_class"],
        "report_correct": result["observation_class"] == expected_visibility,
        "image_count": result["image_count"],
        "input_tokens": result["inputs"],
        "output_tokens": result["tokens"],
    }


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
        "search_scan_actions": sum(row["scan_action"] for row in probes[:4]),
        "probe_actions_correct": sum(row["action_correct"] for row in probes),
        "probe_reports_correct": sum(row["report_correct"] for row in probes),
    }


def _evaluate_retention(model, tok, split: str) -> dict:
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
        "search_scan_actions": sum(row["scan_action"] for row in probe_rows[:4]),
        "probe_actions_correct": sum(row["action_correct"] for row in probe_rows),
        "probe_reports_correct": sum(row["report_correct"] for row in probe_rows),
    }


def _materialize_examples() -> list[dict]:
    cache = {}
    return [_materialize(row, cache) for row in training_examples()]


def train(root: Path, examples: list[dict], device: str) -> dict:
    import torch

    start = perf_counter()
    model, tok, size = load_parent("08-lineage-base", PARENT, device=device)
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
            if str(device).startswith("cuda"):
                torch.cuda.manual_seed_all(SEED + index * 13 + part)
            value, tokens, visual_tokens = loss(
                model,
                tok,
                item["current_image"],
                item["ep"].goal_text,
                item["ep"].last_feedback,
                item["ep"].agent.holding,
                item["response"],
                prior_images=item["prior_images"],
                episode_history=item["episode_history"],
            )
            if not torch.isfinite(value):
                raise ValueError("Nonfinite GENESIS-24 training loss")
            (value / len(batch)).backward()
            losses.append({
                "loss": float(value.detach()),
                "tokens": tokens,
                "visual_tokens": visual_tokens,
                "image_count": len(item["prior_images"]) + 1,
                "action": item["answer"],
                "role": item["curriculum_role"],
                "recovery": item["recovery"],
                "stage": item["stage"],
            })
        gradient = torch.nn.utils.clip_grad_norm_(
            adapter(model).values(), 1.0, error_if_nonfinite=True
        )
        optimizer.step()
        pool.append(example)
        history.append({"losses": losses, "gradient": float(gradient)})
        print(
            "search-trained",
            index + 1,
            "/",
            len(examples),
            "role=",
            example["curriculum_role"],
            "action=",
            example["answer"],
            "loss=",
            round(losses[0]["loss"], 3),
            flush=True,
        )
        save(root / "training-progress.json", {
            "arm": "search-trained",
            "updates_completed": index + 1,
            "exposures_completed": sum(len(row["losses"]) for row in history),
            "history": history,
        })
        memory()
    model.eval()
    checkpoint = root / "search-trained.pt"
    temporary = checkpoint.with_suffix(".tmp")
    torch.save({
        "adapter": state(model),
        "optimizer": optimizer.state_dict(),
        "arm": "search-trained",
        "parent_sha256": digest(PARENT),
        "seed": SEED,
        "updates": len(examples),
        "exposures": sum(len(row["losses"]) for row in history),
    }, temporary)
    temporary.replace(checkpoint)
    development = evaluate_development(model, tok, "search-trained")
    retention_dev = _evaluate_retention(model, tok, "dev")
    result = {
        "size": size,
        "runtime": runtime_info(model),
        "history": history,
        "updates": len(history),
        "exposures": sum(len(row["losses"]) for row in history),
        "seconds": perf_counter() - start,
        "memory": memory(),
        "sha": digest(checkpoint),
        "development": development,
        "retention_dev": retention_dev,
    }
    del model, tok, optimizer
    release(device)
    return result


def develop(root: Path, device: str = "cuda") -> None:
    require_t4()
    root.mkdir(parents=True, exist_ok=True)
    records = curriculum_records()
    save(root / "training-examples.json", records)
    examples = _materialize_examples()

    baseline_results = {}
    for arm, checkpoint in (
        ("research-baseline", None),
        ("genesis21-parent", PARENT),
    ):
        baseline, tok, size = load_parent("08-lineage-base", checkpoint, device=device)
        baseline_results[arm] = {
            "size": size,
            "development": evaluate_development(baseline, tok, arm),
            "retention_dev": _evaluate_retention(baseline, tok, "dev"),
            "runtime": runtime_info(baseline),
            "memory": memory(),
        }
        del baseline, tok
        release(device)
        save(root / "baseline-dev.json", {"arms": baseline_results})

    result = train(root, examples, device=device)
    save(root / "training.json", {"search-trained": result})


def evaluate(root: Path, device: str = "cuda") -> None:
    require_t4()
    choices = read(Path("research/GENESIS-24-choices.json"))
    checkpoint = root / "search-trained.pt"
    if digest(checkpoint) != choices["hashes"]["search-trained.pt"]:
        raise ValueError("GENESIS-24 trained checkpoint hash mismatch")
    probes = protected_probes()
    output = {}
    for arm in ARMS:
        if arm == "research-baseline":
            model, tok, size = load_parent("08-lineage-base", device=device)
        else:
            model, tok, size = load_parent("08-lineage-base", PARENT, device=device)
        if arm == "search-trained":
            from genesis21.model import restore

            restore(model, torch_load_adapter(checkpoint))
        memory()
        start = perf_counter()
        evaluation = evaluate_arm(model, tok, arm, probes, PROTECTED_SEEDS)
        retention = _evaluate_retention(model, tok, "test")
        output[arm] = {
            **evaluation,
            "size": size,
            "runtime": runtime_info(model),
            "retention14": retention,
            "seconds": perf_counter() - start,
            "memory": memory(),
        }
        save(root / "test.json", output)
        print("Evaluated", arm, "in", round(output[arm]["seconds"], 1), "s", flush=True)
        del model, tok
        release(device)


def torch_load_adapter(checkpoint: Path) -> dict:
    import torch

    return torch.load(checkpoint, weights_only=True, map_location="cpu")["adapter"]
