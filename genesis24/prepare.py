"""Lineage, split, rendering, and prompt-binding checks for GENESIS-24."""
from hashlib import sha256
import json
from pathlib import Path
import sys

from autoresearch.runner import digest, read, save
from evoroom.render import render_eye
from evoroom.vision import build_user_text, format_episode_history
from genesis21.model import BASE, MLP, build_prompt
from genesis21.prepare import verify_models as verify_genesis21_models
from genesis22.model import SYSTEM_PROMPT, parse_response
from .rooms import (
    DEV_PROBE_SEEDS,
    DEV_SEEDS,
    PROTECTED_PROBE_SEEDS,
    PROTECTED_SEEDS,
    SEED,
    TRAIN_SEEDS,
    development_probes,
    training_examples,
    visibility_class,
)

PROMPTS = Path("research/GENESIS-24-prompts.json")
PARENT = Path("runs/GENESIS-21/08-lineage-trained.pt")
PARENT_TRAINING = Path("runs/GENESIS-21/training.json")
PARENT_CHOICES = Path("research/GENESIS-21-choices.json")


class _PromptTokenizer:
    def apply_chat_template(self, messages, **kwargs):
        content = messages[1]["content"]
        text = next(item["text"] for item in content if item["type"] == "text")
        count = sum(item["type"] == "image" for item in content)
        images = "".join(
            "<|vision_start|><|image_pad|><|vision_end|>" for _ in range(count)
        )
        return f"{images}\n{text}"


def _prompt_bindings(review: dict) -> dict:
    if review.get("system_prompt") != SYSTEM_PROMPT:
        raise ValueError("Reviewed GENESIS-24 system prompt differs from the actual builder")
    probes = development_probes()
    samples = {
        "search-before-action": (probes[0], 1),
        "use-prior-view": (probes[4], 3),
    }
    if set(review.get("families", {})) != set(samples):
        raise ValueError("GENESIS-24 prompt family roster mismatch")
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
        prior = row["prior_states"][-2:] if image_count == 3 else ()
        frames = [render_eye(state) for state in prior] + [render_eye(row["ep"])]
        frame_hashes = [sha256(frame.tobytes()).hexdigest() for frame in frames]
        if (
            family.get("user") != user
            or family.get("reference_response") != row["response"]
            or family.get("seed") != row["seed"]
            or family.get("image_count") != image_count
            or family.get("expected_action") != row["answer"]
            or family.get("expected_visibility")
            != visibility_class(row["ep"], row["prior_states"])
            or family.get("frame_sha256") != frame_hashes
            or family["expected_action"] in user
        ):
            raise ValueError(f"GENESIS-24 prompt fixture binding mismatch: {name}")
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


def verify_models() -> None:
    verify_genesis21_models()
    choices = read(PARENT_CHOICES)
    if digest(PARENT) != choices["hashes"]["08-lineage-trained.pt"]:
        raise ValueError("GENESIS-21 trained parent differs from its locked checkpoint hash")
    if digest(PARENT_TRAINING) != choices["training"]:
        raise ValueError("GENESIS-21 training record differs from its locked hash")


def curriculum_records() -> list[dict]:
    records = []
    for index, row in enumerate(training_examples()):
        states = [*row["prior_states"][-2:], row["ep"]]
        records.append({
            "index": index,
            "seed": row["seed"],
            "split": row["split"],
            "step": row["ep"].steps,
            "role": row["curriculum_role"],
            "stage": row["stage"],
            "action": row["answer"],
            "response": row["response"],
            "recovery": row["recovery"],
            "visibility": visibility_class(row["ep"], row["prior_states"]),
            "history": format_episode_history(row["ep"].trace),
            "frame_sha256": [
                sha256(render_eye(state).tobytes()).hexdigest()
                for state in states
            ],
        })
    return records


def meta() -> dict:
    examples = training_examples()
    if any(row["split"] != "practice" or row["seed"] not in TRAIN_SEEDS for row in examples):
        raise ValueError("Training examples escaped the practice seed allowlist")
    review = read(PROMPTS)
    bindings = _prompt_bindings(review)
    records = curriculum_records()
    return dict(
        parent=digest(PARENT),
        parent_training=digest(PARENT_TRAINING),
        parent_choices=digest(PARENT_CHOICES),
        genesis15=digest(BASE),
        genesis06=digest(MLP),
        seed=SEED,
        train_seeds=list(TRAIN_SEEDS),
        dev_seeds=list(DEV_SEEDS),
        dev_probe_seeds=list(DEV_PROBE_SEEDS),
        protected_seeds=list(PROTECTED_SEEDS),
        protected_probe_seeds=list(PROTECTED_PROBE_SEEDS),
        training_rows=len(examples),
        initial_search_rows=sum(row["curriculum_role"] == "initial_search" for row in examples),
        recovery_rows=sum(row["recovery"] for row in examples),
        dataset_sha256=sha256(
            json.dumps(records, sort_keys=True, ensure_ascii=False).encode("utf8")
        ).hexdigest(),
        precision="float32 multimodal model; frozen vision encoder; rank-8 text LoRA",
        device="NVIDIA Tesla T4 CUDA only",
        prompt_review=review["study"],
        prompt_bindings=bindings,
    )


if __name__ == "__main__":
    verify_models()
    save(Path(sys.argv[1]) / "meta.json", meta())
