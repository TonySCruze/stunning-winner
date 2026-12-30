"""Integrity and split checks for the GENESIS-22 study inputs."""
from pathlib import Path
import sys
from hashlib import sha256
import json

from autoresearch.runner import digest, read, save
from evoroom.render import render_eye
from evoroom.vision import build_user_text, format_episode_history
from genesis21.prepare import verify_models
from genesis21.model import BASE, MLP, build_prompt
from .model import SYSTEM_PROMPT, parse_response
from .rooms import (
    DEV_SEEDS,
    PROTECTED_SEEDS,
    PROTECTED_PROBE_SEEDS,
    SEED,
    TRAIN_SEEDS,
    development_probes,
    training_examples,
    visibility_class,
)

PROMPTS = Path("research/GENESIS-22-prompts.json")
BASELINE = Path("research/research-baseline.json")


class _PromptTokenizer:
    def apply_chat_template(self, messages, **kwargs):
        content = messages[1]["content"]
        text = next(item["text"] for item in content if item["type"] == "text")
        count = sum(item["type"] == "image" for item in content)
        images = "".join(
            "<|vision_start|><|image_pad|><|vision_end|>" for _ in range(count)
        )
        return f"{images}\n{text}"


def curriculum_records() -> list[dict]:
    records = []
    for row in training_examples():
        ep = row["ep"]
        frames = [render_eye(state) for state in row["prior_states"][-2:]]
        frames.append(render_eye(ep))
        records.append({
            "seed": row["seed"],
            "split": row["split"],
            "step": ep.steps,
            "action": row["answer"],
            "response": row["response"],
            "recovery": row["recovery"],
            "visibility": visibility_class(ep, row["prior_states"]),
            "history": format_episode_history(ep.trace),
            "frame_sha256": [sha256(frame.tobytes()).hexdigest() for frame in frames],
        })
    return records


def _prompt_bindings(review: dict) -> dict:
    if review.get("system_prompt") != SYSTEM_PROMPT:
        raise ValueError("Reviewed GENESIS-22 system prompt differs from the actual builder")
    probes = development_probes()
    samples = {
        "spatial-search": (probes[0], 1),
        "spatial-memory": (probes[4], 3),
    }
    if set(review["families"]) != set(samples):
        raise ValueError("GENESIS-22 prompt family roster mismatch")
    hashes = {}
    for name, (row, image_count) in samples.items():
        family = review["families"][name]
        history = format_episode_history(row["ep"].trace)
        user = build_user_text(
            row["ep"].goal_text,
            row["ep"].last_feedback,
            row["ep"].agent.holding,
            episode_history=history,
        )
        if image_count > 1:
            user = (
                f"Visual sequence: {image_count} frames in chronological order; "
                "the final frame is the current view.\n" + user
            )
        frames = [
            render_eye(state)
            for state in (row["prior_states"][-2:] if image_count == 3 else ())
        ] + [render_eye(row["ep"])]
        frame_hashes = [sha256(frame.tobytes()).hexdigest() for frame in frames]
        if (
            family["user"] != user
            or family["reference_response"] != row["response"]
            or family["seed"] != row["seed"]
            or family["image_count"] != image_count
            or family["expected_action"] != row["answer"]
            or family["expected_visibility"] != visibility_class(row["ep"], row["prior_states"])
            or family["frame_sha256"] != frame_hashes
            or family["expected_action"] in user
        ):
            raise ValueError(f"GENESIS-22 prompt fixture binding mismatch: {name}")
        response = parse_response(family["reference_response"])
        if not response["format_valid"] or response["action"] != family["expected_action"]:
            raise ValueError(f"Invalid reviewed reference response for {name}")
        prompt = build_prompt(
            _PromptTokenizer(),
            row["ep"].goal_text,
            row["ep"].last_feedback,
            row["ep"].agent.holding,
            49 * image_count,
            system_prompt=SYSTEM_PROMPT,
            episode_history=history,
            image_count=image_count,
        )
        if prompt.count("<|image_pad|>") != 49 * image_count:
            raise ValueError(f"Image tokens do not match reviewed frame count: {name}")
        hashes[name] = sha256(prompt.encode("utf8")).hexdigest()
    return hashes


def meta():
    baseline = read(BASELINE)
    parent_hash = digest(BASE)
    mlp_hash = digest(MLP)
    if baseline["checkpoint"] != BASE.as_posix() or baseline["sha256"] != parent_hash:
        raise ValueError("GENESIS-22 parent does not match the pinned research baseline")
    examples = training_examples()
    if any(row["split"] != "practice" or row["seed"] not in TRAIN_SEEDS for row in examples):
        raise ValueError("Training examples escaped the practice seed allowlist")
    review = read(PROMPTS)
    bindings = _prompt_bindings(review)
    records = curriculum_records()
    return dict(
        parent=parent_hash,
        mlp=mlp_hash,
        parent_study=baseline["study"],
        baseline=digest(BASELINE),
        prompts=digest(PROMPTS),
        seed=SEED,
        train_seeds=list(TRAIN_SEEDS),
        dev_seeds=list(DEV_SEEDS),
        protected_seeds=list(PROTECTED_SEEDS),
        protected_probe_seeds=list(PROTECTED_PROBE_SEEDS),
        training_rows=len(examples),
        recovery_rows=sum(row["recovery"] for row in examples),
        dataset_sha256=sha256(
            json.dumps(records, sort_keys=True, ensure_ascii=False).encode("utf8")
        ).hexdigest(),
        precision="native float32 CPU (loaded from BF16, frozen ViT)",
        device="CPU only (3 threads, no CUDA)",
        prompt_review=review["study"],
        prompt_bindings=bindings,
    )


if __name__ == "__main__":
    verify_models()
    save(Path(sys.argv[1]) / "meta.json", meta())
