"""Fresh, split-isolated EvoRoom layouts and teacher trajectories."""
from collections import Counter
from copy import deepcopy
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
from genesis22.rooms import _angle_diff, _desired_yaw, visible_in_view

SEED = 4024
TRAIN_SEEDS = tuple(range(930001, 930009))
DEV_SEEDS = tuple(range(930011, 930015))
DEV_PROBE_SEEDS = tuple(range(930021, 930029))
PROTECTED_SEEDS = tuple(range(930031, 930039))
PROTECTED_PROBE_SEEDS = tuple(range(930041, 930049))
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
    side = -1.0 if seed % 2 else 1.0
    yaw = (target_yaw + side * rng.choice((55.0, 75.0, 95.0, 110.0))) % 360.0
    target_id = f"{target_color}_block"
    bin_id = f"{bin_color}_bin"
    return Episode(
        layout_id=f"g24-{split}-{seed}",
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


def _target(ep: Episode) -> Obj:
    target_id = ep.target_bin if ep.agent.holding == ep.target_block else ep.target_block
    target = _obj_by_id(ep, target_id)
    if target is None:
        raise ValueError(f"Missing task target {target_id}")
    return target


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
    target = _target(ep)
    desired = _desired_yaw(agent.x, agent.z, target.x, target.z)
    diff = _angle_diff(desired, agent.yaw_deg)

    if not visible_in_view(ep, target):
        return "turn_left" if diff > 0 else "turn_right"

    if agent.holding != ep.target_block:
        if _dist_xz(agent.x, agent.z, target.x, target.z) <= REACH_DIST:
            return "pick_up"
    else:
        fx, fz = _forward_vec(agent.yaw_deg)
        drop_x, drop_z = agent.x + fx * 0.65, agent.z + fz * 0.65
        if _dist_xz(drop_x, drop_z, target.x, target.z) <= target.size * 0.70:
            return "drop"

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
        visibility = visibility_class(ep, prior_states)
        if visibility == "current":
            observation = f"I can see the {target.color} {target.kind} in this view."
            next_step = "Use its current position to approach or interact."
        elif visibility == "earlier":
            observation = f"I saw the {target.color} {target.kind} in an earlier view."
            next_step = "Use the earlier view and current feedback to continue."
        else:
            observation = f"I have not seen the {target.color} {target.kind} yet."
            next_step = "Inspect another part of the room before approaching."
    return f"Observation: {observation}\nNext: {next_step}\nAction: {action}"


def _stage(ep: Episode, prior_states: tuple[Episode, ...]) -> str:
    if check_goal(ep):
        return "complete"
    target = _target(ep)
    visible = visible_in_view(ep, target)
    if not visible:
        return "search" if visibility_class(ep, prior_states) == "not_yet" else "revisit"
    if ep.agent.holding != ep.target_block:
        if _dist_xz(ep.agent.x, ep.agent.z, target.x, target.z) <= REACH_DIST:
            return "pickup"
        return "approach"
    fx, fz = _forward_vec(ep.agent.yaw_deg)
    drop_x, drop_z = ep.agent.x + fx * 0.65, ep.agent.z + fz * 0.65
    if _dist_xz(drop_x, drop_z, target.x, target.z) <= target.size * 0.70:
        return "drop"
    return "carry_approach"


def trajectory(seed: int, split: str) -> list[dict]:
    ep = build_room(seed, split)
    rows = []
    previous_states = []
    for _ in range(MAX_STEPS):
        state = deepcopy(ep)
        prior = tuple(deepcopy(previous_states[-2:]))
        action = teacher_action(ep)
        stage = _stage(state, prior)
        if stage in ("search", "revisit") and action not in ("turn_left", "turn_right"):
            raise AssertionError(f"Teacher acted without searching in {split} task {seed}")
        rows.append({
            "seed": seed,
            "split": split,
            "ep": state,
            "prior_states": prior,
            "answer": action,
            "response": rationale(state, prior, action),
            "recovery": False,
            "stage": stage,
        })
        result = step_episode(ep, action, meta={"actor": "teacher"})
        if not result["ok"]:
            raise AssertionError((seed, action, result["feedback"]))
        previous_states.append(state)
        if ep.done:
            if not ep.success:
                raise AssertionError(f"Teacher failed {split} task {seed}")
            return rows
    raise AssertionError(f"Teacher exceeded {MAX_STEPS} steps on {split} task {seed}")


def _recovery_example(row: dict) -> dict:
    failed = deepcopy(row["ep"])
    wrong = "pick_up" if failed.agent.holding else "drop"
    result = step_episode(failed, wrong, meta={"actor": "simulated agent"})
    if result["ok"]:
        raise AssertionError(f"Expected a rejected action, got {wrong}")
    prior = (*row["prior_states"], deepcopy(row["ep"]))[-2:]
    action = teacher_action(failed)
    stage = _stage(failed, tuple(prior))
    if stage in ("search", "revisit") and action not in ("turn_left", "turn_right"):
        raise AssertionError("Recovery teacher acted before searching")
    return {
        "seed": row["seed"],
        "split": row["split"],
        "ep": failed,
        "prior_states": tuple(prior),
        "answer": action,
        "response": rationale(failed, tuple(prior), action),
        "recovery": True,
        "stage": stage,
    }


def training_examples() -> list[dict]:
    episodes = {
        seed: trajectory(seed, "practice")
        for seed in TRAIN_SEEDS
    }
    selected = []
    used = set()
    for seed in TRAIN_SEEDS:
        row = episodes[seed][0]
        if row["stage"] != "search" or row["answer"] not in ("turn_left", "turn_right"):
            raise AssertionError(f"Practice seed {seed} does not start with unseen-target search")
        selected.append({**row, "curriculum_role": "initial_search"})
        used.add((seed, row["ep"].steps, False))

    recoveries = []
    for seed in TRAIN_SEEDS:
        rows = episodes[seed]
        candidates = [row for row in rows if row["ep"].steps >= 3 and row["answer"] != "done"]
        if not candidates:
            raise AssertionError(f"No recovery state for practice seed {seed}")
        row = candidates[len(candidates) // 2]
        recovery = _recovery_example(row)
        recovery["curriculum_role"] = "feedback_recovery"
        recoveries.append(recovery)
    selected.extend(recoveries)

    clean = [
        row
        for rows in episodes.values()
        for row in rows
        if (row["seed"], row["ep"].steps, False) not in used
        and row["stage"] != "search"
    ]
    action_order = ("turn_left", "turn_right", "move_forward", "pick_up", "drop", "done")
    clean_selected = []
    clean_used = set()
    for action in action_order:
        matches = [row for row in clean if row["answer"] == action]
        for row in matches[:2]:
            key = (row["seed"], row["ep"].steps)
            if key not in clean_used:
                clean_selected.append(row)
                clean_used.add(key)
    while len(clean_selected) < 16:
        remaining = [
            row for row in clean
            if (row["seed"], row["ep"].steps) not in clean_used
        ]
        if not remaining:
            break
        counts = Counter(row["answer"] for row in clean_selected)
        row = min(
            remaining,
            key=lambda item: (
                counts[item["answer"]],
                item["seed"],
                item["ep"].steps,
            ),
        )
        clean_selected.append(row)
        clean_used.add((row["seed"], row["ep"].steps))
    selected.extend({**row, "curriculum_role": "stage_balanced"} for row in clean_selected[:16])

    if len(selected) != 32:
        raise AssertionError(f"Expected 32 practice examples, got {len(selected)}")
    if sum(row["curriculum_role"] == "initial_search" for row in selected) != 8:
        raise AssertionError("The curriculum must preserve all eight initial search examples")
    if sum(row["recovery"] for row in selected) != 8:
        raise AssertionError("The curriculum must preserve eight feedback-recovery examples")
    return selected


def search_probe(seed: int, split: str) -> dict:
    row = trajectory(seed, split)[0]
    if row["stage"] != "search":
        raise AssertionError(f"Search probe target is already visible for seed {seed}")
    return row


def memory_probe(seed: int, split: str) -> dict:
    ep = build_room(seed, split)
    target = _target(ep)
    ep.agent.yaw_deg = _desired_yaw(ep.agent.x, ep.agent.z, target.x, target.z)
    seen = deepcopy(ep)
    turn = "turn_left" if seed % 2 == 0 else "turn_right"
    intermediate_states = []
    for _ in range(2):
        result = step_episode(ep, turn, meta={"actor": "harness"})
        if not result["ok"]:
            raise AssertionError(f"Memory-probe setup action rejected: {turn}")
        intermediate_states.append(deepcopy(ep))
    current = deepcopy(ep)
    prior = (seen, intermediate_states[0])
    if not visible_in_view(seen) or visible_in_view(current):
        raise AssertionError(f"Memory probe does not isolate earlier-view evidence: {seed}")
    action = teacher_action(current)
    if action not in ("turn_left", "turn_right"):
        raise AssertionError(f"Memory probe does not require a search turn: {seed}")
    return {
        "seed": seed,
        "split": split,
        "ep": current,
        "prior_states": prior,
        "answer": action,
        "response": rationale(current, prior, action),
        "recovery": False,
        "stage": "revisit",
    }


def _probes(search_seeds: tuple[int, ...], memory_seeds: tuple[int, ...], split: str) -> list[dict]:
    return [search_probe(seed, split) for seed in search_seeds] + [
        memory_probe(seed, split) for seed in memory_seeds
    ]


def development_probes() -> list[dict]:
    return _probes(DEV_PROBE_SEEDS[:4], DEV_PROBE_SEEDS[4:], "dev")


def protected_probes() -> list[dict]:
    return _probes(
        PROTECTED_PROBE_SEEDS[:4],
        PROTECTED_PROBE_SEEDS[4:],
        "protected",
    )


def protected_rollouts() -> list[Episode]:
    return [build_room(seed, "protected") for seed in PROTECTED_SEEDS]
