"""Verify the spatial-trained parent and bind reviewed GENESIS-23 prompts."""
import json
import os
from hashlib import sha256
from pathlib import Path
import sys

from autoresearch.runner import digest, read, save
from evoroom.render import render_eye
from evoroom.vision import build_user_text, format_episode_history
from genesis21.model import BASE, MLP, build_prompt, device_info, resolve_device
from genesis21.prepare import verify_models
from genesis22.model import SYSTEM_PROMPT, parse_response
from genesis22.prepare import _PromptTokenizer
from genesis22.rooms import visibility_class
from . import study_id
from .rooms import (
    ALL_SEEDS,
    DEV_ROLLOUT_SEEDS,
    DEV_SEARCH_SEEDS,
    DEV_MEMORY_SEEDS,
    PROTECTED_ROLLOUT_SEEDS,
    PROTECTED_SEARCH_SEEDS,
    PROTECTED_MEMORY_SEEDS,
    development_probes,
)

GENESIS21_CHOICES = Path("research/GENESIS-21-choices.json")
GENESIS21_TRAINING = Path("runs/GENESIS-21/training.json")
GENESIS21_REVIEW = Path("research/GENESIS-21-development-review.md")
PARENT = Path("runs/GENESIS-21/08-lineage-trained.pt")
BASELINE = Path("research/research-baseline.json")
STUDY_ID = study_id()
PROMPTS = Path("research") / f"{STUDY_ID}-prompts.json"


def selected_device():
    return resolve_device(os.environ.get("EVOMIND_DEVICE", "cpu"))


def _prompt_bindings(review: dict) -> dict:
    if review.get("system_prompt") != SYSTEM_PROMPT:
        raise ValueError("Reviewed GENESIS-23 system prompt differs from the inference builder")
    probes = development_probes()
    samples = {
        "spatial-search": (probes[0], 1),
        "spatial-memory": (probes[2], 3),
    }
    if set(review["families"]) != set(samples):
        raise ValueError("GENESIS-23 prompt family roster mismatch")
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
        states = row["prior_states"][-2:] if image_count == 3 else ()
        frames = [render_eye(state) for state in states] + [render_eye(row["ep"])]
        frame_hashes = [sha256(frame.tobytes()).hexdigest() for frame in frames]
        if (
            family["user"] != user
            or family["reference_response"] != row["response"]
            or family["seed"] != row["seed"]
            or family["image_count"] != image_count
            or family["expected_action"] != row["answer"]
            or family["expected_visibility"] != visibility_class(
                row["ep"], row["prior_states"]
            )
            or family["frame_sha256"] != frame_hashes
            or family["expected_action"] in user
        ):
            raise ValueError(f"GENESIS-23 prompt fixture binding mismatch: {name}")
        parsed = parse_response(family["reference_response"])
        if not parsed["format_valid"] or parsed["action"] != family["expected_action"]:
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


def meta() -> dict:
    execution = device_info(selected_device())
    baseline = read(BASELINE)
    choices = read(GENESIS21_CHOICES)
    training = read(GENESIS21_TRAINING)
    parent_hash = digest(PARENT)
    base_hash = digest(BASE)
    mlp_hash = digest(MLP)
    parent_name = PARENT.name
    parent_record = training["08-lineage-trained"]
    if baseline["checkpoint"] != BASE.as_posix() or baseline["sha256"] != base_hash:
        raise ValueError("General research baseline changed from the GENESIS-15 ancestor")
    if choices["parent"] != base_hash or choices["mlp"] != mlp_hash:
        raise ValueError("GENESIS-21 ancestry no longer matches its pinned GENESIS-15 parent")
    if (
        choices["hashes"].get(parent_name) != parent_hash
        or parent_record.get("sha") != parent_hash
        or choices["training"] != digest(GENESIS21_TRAINING)
    ):
        raise ValueError("GENESIS-21 visual parent differs from its locked training record")
    probes = read(PROMPTS)
    bindings = _prompt_bindings(probes)
    if len(ALL_SEEDS) != len(set(ALL_SEEDS)):
        raise ValueError("GENESIS-23 seed rosters overlap")
    seed_record = {
        "development_rollouts": list(DEV_ROLLOUT_SEEDS),
        "development_search": list(DEV_SEARCH_SEEDS),
        "development_memory": list(DEV_MEMORY_SEEDS),
        "protected_rollouts": list(PROTECTED_ROLLOUT_SEEDS),
        "protected_search": list(PROTECTED_SEARCH_SEEDS),
        "protected_memory": list(PROTECTED_MEMORY_SEEDS),
    }
    return {
        "study": STUDY_ID,
        "parent": parent_hash,
        "parent_file": PARENT.as_posix(),
        "parent_study": "GENESIS-21",
        "parent_arm": "08-lineage-trained",
        "parent_choices": digest(GENESIS21_CHOICES),
        "parent_training": digest(GENESIS21_TRAINING),
        "parent_development_review": digest(GENESIS21_REVIEW),
        "genesis15_ancestor": base_hash,
        "genesis06_mlp": mlp_hash,
        "general_baseline": digest(BASELINE),
        "system_prompt": SYSTEM_PROMPT,
        "prompt_review": probes["study"],
        "prompt_review_sha256": digest(PROMPTS),
        "prompt_bindings": bindings,
        "seeds": seed_record,
        "seed_roster_sha256": sha256(
            json.dumps(seed_record, sort_keys=True).encode("utf8")
        ).hexdigest(),
        "execution": execution,
    }


if __name__ == "__main__":
    verify_models()
    save(Path(sys.argv[1]) / "meta.json", meta())
