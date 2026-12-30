"""Procedural, split-isolated EvoRoom tasks for GENESIS-22."""
from copy import deepcopy
from collections import Counter
import math
from random import Random

from evoroom.world import (
    Agent,
    Episode,
    Obj,
    REACH_DIST,
    _dist_xz,
    _forward_vec,
    _obj_by_id,
    check_goal,
    step_episode,
)

SEED = 4022
TRAIN_SEEDS = tuple(range(100, 108))
DEV_SEEDS = (201, 202, 203, 204)
PROTECTED_SEEDS = tuple(range(500, 508))
PROTECTED_PROBE_SEEDS = tuple(range(520, 528))
MAX_STEPS = 24
COLORS = ("red", "yellow", "blue", "green")
POSITIONS = ((-2.1, 0.2), (2.1, 0.2), (-2.1, -2.0), (2.1, -2.0), (0.0, -1.5))


def build_room(seed: int, split: str) -> Episode:
    if split not in ("practice", "dev", "protected"):
        raise ValueError(f"Invalid split: {split}")
    rng = Random(seed)
    target_color, bin_color, distractor_color = rng.sample(COLORS, 3)
    layouts = [
        (target_pos, bin_pos, distractor_pos)
        for target_pos in POSITIONS
        for bin_pos in POSITIONS
        for distractor_pos in POSITIONS
        if len({target_pos, bin_pos, distractor_pos}) == 3
        and _dist_xz(*target_pos, *distractor_pos) >= 3.0
    ]
    target_pos, bin_pos, distractor_pos = rng.choice(layouts)
    agent_x = rng.choice((-0.65, 0.0, 0.65))
    agent_z = rng.choice((1.8, 2.2))
    target_yaw = _desired_yaw(agent_x, agent_z, target_pos[0], target_pos[1])
    yaw = (target_yaw + rng.choice((-70.0, -55.0, 55.0, 70.0))) % 360.0
    target_id = f"{target_color}_block"
    bin_id = f"{bin_color}_bin"
    episode = Episode(
        layout_id=f"g22-{split}-{seed}",
        split=split,
        goal_text=(
            f"Find the {target_color} block, put it in the {bin_color} bin, "
            "and finish when the task is complete."
        ),
        goal_type="block_in_bin",
        target_block=target_id,
        target_bin=bin_id,
        agent=Agent(x=agent_x, y=0.55, z=agent_z, yaw_deg=yaw, pitch_deg=-8.0),
        objects=[
            Obj(target_id, "block", target_color, target_pos[0], 0.21, target_pos[1], 0.42),
            Obj(bin_id, "bin", bin_color, bin_pos[0], 0.18, bin_pos[1], 0.78),
            Obj(
                f"{distractor_color}_block",
                "block",
                distractor_color,
                distractor_pos[0],
                0.21,
                distractor_pos[1],
                0.42,
            ),
        ],
        max_steps=MAX_STEPS,
    )
    return episode


def _angle_diff(target_deg: float, current_deg: float) -> float:
    return (target_deg - current_deg + 180.0) % 360.0 - 180.0


def _desired_yaw(ax: float, az: float, tx: float, tz: float) -> float:
    return math.degrees(math.atan2(-(tx - ax), -(tz - az))) % 360.0


def _target(ep: Episode) -> Obj:
    target_id = ep.target_bin if ep.agent.holding == ep.target_block else ep.target_block
    target = _obj_by_id(ep, target_id)
    if target is None:
        raise ValueError(f"Missing task target {target_id}")
    return target


def visible_in_view(ep: Episode, target: Obj | None = None) -> bool:
    target = target or _target(ep)
    distance = _dist_xz(ep.agent.x, ep.agent.z, target.x, target.z)
    yaw = _desired_yaw(ep.agent.x, ep.agent.z, target.x, target.z)
    radius = target.size * math.sqrt(3.0) / 2.0
    angular_radius = math.degrees(math.atan2(radius, max(distance, 0.001)))
    target_pitch = math.degrees(
        math.atan2(target.y - (ep.agent.y + 0.12), max(distance, 0.001))
    )
    return (
        distance <= 7.0 + radius
        and abs(_angle_diff(yaw, ep.agent.yaw_deg)) <= 34.0 + angular_radius
        and abs(target_pitch - ep.agent.pitch_deg) <= 34.0 + angular_radius
    )


def visibility_class(ep: Episode, prior_states: tuple[Episode, ...]) -> str:
    if check_goal(ep):
        return "completed"
    target = _target(ep)
    if visible_in_view(ep, target):
        return "current"
    if any(
        (old_target := _obj_by_id(old, target.id)) is not None
        and visible_in_view(old, old_target)
        for old in prior_states
    ):
        return "earlier"
    return "not_yet"


def teacher_action(ep: Episode) -> str:
    if check_goal(ep):
        return "done"
    agent = ep.agent
    if not agent.holding:
        target = _obj_by_id(ep, ep.target_block)
        if target is None:
            raise ValueError("Missing target block")
        if _dist_xz(agent.x, agent.z, target.x, target.z) <= REACH_DIST:
            return "pick_up"
    else:
        target = _obj_by_id(ep, ep.target_bin)
        if target is None:
            raise ValueError("Missing target bin")
        fx, fz = _forward_vec(agent.yaw_deg)
        drop_x, drop_z = agent.x + fx * 0.65, agent.z + fz * 0.65
        if _dist_xz(drop_x, drop_z, target.x, target.z) <= target.size * 0.70:
            return "drop"
    desired = _desired_yaw(agent.x, agent.z, target.x, target.z)
    diff = _angle_diff(desired, agent.yaw_deg)
    if diff > 22.0:
        return "turn_left"
    if diff < -22.0:
        return "turn_right"
    return "move_forward"


def rationale(ep: Episode, prior_states: tuple[Episode, ...], action: str) -> str:
    if check_goal(ep):
        observation = "The requested block is in the bin."
        next_step = "Confirm the completed task."
    else:
        target = _target(ep)
        view_class = visibility_class(ep, prior_states)
        if view_class == "current":
            observation = f"I can see the {target.color} {target.kind} in this view."
            next_step = "Use its current position to approach or interact."
        elif view_class == "earlier":
            observation = f"I saw the {target.color} {target.kind} in an earlier view."
            next_step = "Use the earlier view and current feedback to continue."
        else:
            observation = f"I have not seen the {target.color} {target.kind} yet."
            next_step = "Inspect another part of the room before approaching."
        if ep.agent.holding == ep.target_block:
            next_step = "Find the bin while keeping track of the block I am carrying."
    return f"Observation: {observation}\nNext: {next_step}\nAction: {action}"


def trajectory(seed: int, split: str) -> list[dict]:
    ep = build_room(seed, split)
    out = []
    previous_states = []
    for _ in range(MAX_STEPS):
        state = deepcopy(ep)
        prior_states = tuple(deepcopy(previous_states[-2:]))
        action = teacher_action(ep)
        out.append({
            "seed": seed,
            "split": split,
            "ep": state,
            "prior_states": prior_states,
            "answer": action,
            "response": rationale(state, prior_states, action),
            "recovery": False,
        })
        result = step_episode(ep, action, meta={"actor": "teacher"})
        if not result["ok"]:
            raise AssertionError((seed, action, result["feedback"]))
        previous_states.append(state)
        if ep.done:
            if not ep.success:
                raise AssertionError(f"Teacher failed {split} task {seed}")
            return out
    raise AssertionError(f"Teacher exceeded {MAX_STEPS} steps on {split} task {seed}")


def _recovery_examples(rows: list[dict]) -> list[dict]:
    recovered = []
    for row in rows:
        failed = deepcopy(row["ep"])
        wrong = "pick_up" if failed.agent.holding else "drop"
        result = step_episode(failed, wrong, meta={"actor": "simulated agent"})
        if result["ok"]:
            raise AssertionError(f"Expected a rejected action, got {wrong}")
        prior = (*row["prior_states"], deepcopy(row["ep"]))[-2:]
        action = teacher_action(failed)
        recovered.append({
            "seed": row["seed"],
            "split": row["split"],
            "ep": failed,
            "prior_states": tuple(prior),
            "answer": action,
            "response": rationale(failed, tuple(prior), action),
            "recovery": True,
        })
    return recovered


def _sample(rows: list[dict], count: int) -> list[dict]:
    by_action = {}
    for row in rows:
        by_action.setdefault(row["answer"], []).append(row)
    selected = []
    used = set()
    for action in ("turn_left", "turn_right", "move_forward", "pick_up", "drop", "done"):
        for row in by_action.get(action, [])[:2]:
            selected.append(row)
            used.add((row["seed"], row["ep"].steps, row["recovery"]))
    recovery_rows = _recovery_examples(rows[::4])
    for row in recovery_rows[:4]:
        selected.append(row)
        used.add((row["seed"], row["ep"].steps, row["recovery"]))
    while len(selected) < count:
        counts = Counter(row["answer"] for row in selected if not row["recovery"])
        remaining = [
            row for row in rows
            if (row["seed"], row["ep"].steps, row["recovery"]) not in used
        ]
        if not remaining:
            break
        row = min(remaining, key=lambda item: (counts[item["answer"]], item["seed"], item["ep"].steps))
        selected.append(row)
        used.add((row["seed"], row["ep"].steps, row["recovery"]))
    if len(selected) < count:
        for row in recovery_rows[4:]:
            if len(selected) >= count:
                break
            key = (row["seed"], row["ep"].steps, row["recovery"])
            if key not in used:
                selected.append(row)
                used.add(key)
    return selected[:count]


def training_examples() -> list[dict]:
    rows = [
        row
        for seed in TRAIN_SEEDS
        for row in trajectory(seed, "practice")
    ]
    examples = _sample(rows, 32)
    if len(examples) != 32:
        raise AssertionError("Training curriculum must contain exactly 32 examples")
    if not any(row["recovery"] for row in examples):
        raise AssertionError("Training curriculum must include feedback recovery")
    return examples


def probe_states(
    search_seeds: tuple[int, ...],
    memory_seeds: tuple[int, ...],
    split: str,
) -> list[dict]:
    return [search_probe(seed, split) for seed in search_seeds] + [
        memory_probe(seed, split) for seed in memory_seeds
    ]


def search_probe(seed: int, split: str) -> dict:
    row = trajectory(seed, split)[0]
    if visible_in_view(row["ep"]):
        raise AssertionError(f"Search probe target is already visible for seed {seed}")
    return row


def memory_probe(seed: int, split: str) -> dict:
    ep = build_room(seed, split)
    target = _target(ep)
    ep.agent.yaw_deg = _desired_yaw(ep.agent.x, ep.agent.z, target.x, target.z)
    seen = deepcopy(ep)
    step_episode(ep, "turn_left", meta={"actor": "harness"})
    intermediate = deepcopy(ep)
    step_episode(ep, "turn_left", meta={"actor": "harness"})
    current = deepcopy(ep)
    prior_states = (seen, intermediate)
    if not visible_in_view(seen) or visible_in_view(current):
        raise AssertionError(f"Memory probe does not isolate earlier-view evidence: {seed}")
    action = teacher_action(current)
    return {
        "seed": seed,
        "split": split,
        "ep": current,
        "prior_states": prior_states,
        "answer": action,
        "response": rationale(current, prior_states, action),
        "recovery": False,
    }


def development_probes() -> list[dict]:
    return probe_states(DEV_SEEDS, DEV_SEEDS, "dev")


def protected_probes() -> list[dict]:
    return probe_states(
        PROTECTED_PROBE_SEEDS[:4],
        PROTECTED_PROBE_SEEDS[4:],
        "protected",
    )


def protected_rollouts() -> list[Episode]:
    return [build_room(seed, "protected") for seed in PROTECTED_SEEDS]
