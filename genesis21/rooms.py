"""EvoRoom layouts, strict train/dev/protected split, and deterministic teacher."""
from copy import deepcopy
import math
from evoroom.world import (
    Agent, Obj, Episode, make_layout, check_goal, step_episode,
    _dist_xz, _obj_by_id, _forward_vec, REACH_DIST,
)

PRACTICE_ROOMS = ("practice-1", "practice-2", "practice-3", "practice-4")
DEV_ROOMS = ("dev-1",)
EVAL_ROOMS = ("practice-1", "practice-2", "protected-1", "protected-2")
PROTECTED_ROOMS = ("protected-1", "protected-2")
MAX_STEPS = 20


def build_room(room_id: str) -> Episode:
    if room_id in ("practice-1", "practice-2", "dev-1", "protected-1"):
        ep = make_layout(room_id)
        ep.max_steps = MAX_STEPS
        return ep
    if room_id == "practice-3":
        # Variant red->blue room requiring right-hand start & turn
        return Episode(
            layout_id=room_id,
            split="practice",
            goal_text="Find the red block, pick it up, drop it in the blue bin, then say done.",
            goal_type="block_in_bin",
            target_block="red_block",
            target_bin="blue_bin",
            agent=Agent(x=1.4, y=0.55, z=1.4, yaw_deg=45.0, pitch_deg=-8.0),
            objects=[
                Obj("red_block", "block", "red", 0.2, 0.21, -0.3, 0.42),
                Obj("yellow_block", "block", "yellow", -2.1, 0.21, 0.9, 0.42),
                Obj("blue_bin", "bin", "blue", -1.4, 0.18, -1.8, 0.78),
                Obj("green_button", "button", "green", 2.1, 0.55, -2.0, 0.46),
                Obj("table", "table", "yellow", 0.0, 0.30, -3.1, 1.15),
            ],
            max_steps=MAX_STEPS,
        )
    if room_id == "practice-4":
        # Variant button room with pedestal on the left
        return Episode(
            layout_id=room_id,
            split="practice",
            goal_text="Walk over and press the green button, then say done.",
            goal_type="press_button",
            target_button="green_button",
            agent=Agent(x=0.9, y=0.55, z=1.7, yaw_deg=-15.0, pitch_deg=-6.0),
            objects=[
                Obj("red_block", "block", "red", 2.2, 0.21, 0.2, 0.42),
                Obj("blue_block", "block", "blue", -1.8, 0.21, 1.1, 0.42),
                Obj("green_bin", "bin", "green", 1.7, 0.18, -2.0, 0.78),
                Obj("green_button", "button", "green", -1.0, 0.55, -0.8, 0.46),
                Obj("table", "table", "yellow", 0.0, 0.30, -3.1, 1.15),
            ],
            max_steps=MAX_STEPS,
        )
    if room_id == "protected-2":
        # Strictly held-out button room with shifted pedestal & distractors
        return Episode(
            layout_id=room_id,
            split="protected",
            goal_text="Walk over and press the green button, then say done.",
            goal_type="press_button",
            target_button="green_button",
            agent=Agent(x=-1.3, y=0.55, z=1.8, yaw_deg=-25.0, pitch_deg=-8.0),
            objects=[
                Obj("yellow_block", "block", "yellow", -2.2, 0.21, -0.2, 0.42),
                Obj("red_block", "block", "red", 0.4, 0.21, 0.9, 0.42),
                Obj("blue_bin", "bin", "blue", -1.8, 0.18, -2.2, 0.78),
                Obj("green_button", "button", "green", 1.1, 0.55, -0.9, 0.46),
                Obj("table", "table", "yellow", 1.8, 0.30, -2.9, 1.15),
            ],
            max_steps=MAX_STEPS,
        )
    raise ValueError(f"Unknown room: {room_id}")


def _angle_diff(target_deg: float, current_deg: float) -> float:
    return (target_deg - current_deg + 180.0) % 360.0 - 180.0


def _desired_yaw(ax: float, az: float, tx: float, tz: float) -> float:
    # Forward is (-sin(yaw), -cos(yaw))
    return math.degrees(math.atan2(-(tx - ax), -(tz - az))) % 360.0


def teacher_action(ep: Episode) -> str:
    if check_goal(ep):
        return "done"
    a = ep.agent
    if ep.goal_type == "press_button":
        tgt = _obj_by_id(ep, ep.target_button)
        dist = _dist_xz(a.x, a.z, tgt.x, tgt.z)
        if dist <= REACH_DIST:
            return "press"
        diff = _angle_diff(_desired_yaw(a.x, a.z, tgt.x, tgt.z), a.yaw_deg)
        if diff > 22.0:
            return "turn_left"
        if diff < -22.0:
            return "turn_right"
        return "move_forward"

    # block_in_bin
    blk = _obj_by_id(ep, ep.target_block)
    bn = _obj_by_id(ep, ep.target_bin)
    if a.holding != blk.id:
        dist = _dist_xz(a.x, a.z, blk.x, blk.z)
        if dist <= REACH_DIST:
            return "pick_up"
        diff = _angle_diff(_desired_yaw(a.x, a.z, blk.x, blk.z), a.yaw_deg)
        if diff > 22.0:
            return "turn_left"
        if diff < -22.0:
            return "turn_right"
        return "move_forward"

    fx, fz = _forward_vec(a.yaw_deg)
    drop_x = a.x + fx * 0.65
    drop_z = a.z + fz * 0.65
    if _dist_xz(drop_x, drop_z, bn.x, bn.z) <= bn.size * 0.70:
        return "drop"
    diff = _angle_diff(_desired_yaw(a.x, a.z, bn.x, bn.z), a.yaw_deg)
    if diff > 22.0:
        return "turn_left"
    if diff < -22.0:
        return "turn_right"
    return "move_forward"


def trajectory(room_id: str) -> list[dict]:
    ep = build_room(room_id)
    out = []
    for _ in range(MAX_STEPS):
        act = teacher_action(ep)
        out.append({
            "room_id": room_id,
            "split": ep.split,
            "ep": deepcopy(ep),
            "answer": act,
        })
        res = step_episode(ep, act)
        assert res["ok"], (room_id, act, res["feedback"])
        if ep.done:
            assert ep.success, (room_id, "teacher ended without success")
            return out
    raise AssertionError(f"Teacher did not finish {room_id}")


def training_examples() -> list[dict]:
    """Balanced visual curriculum strictly from practice-1..4 covering ALL action phases."""
    by_action = {}
    all_rows = []
    for rid in PRACTICE_ROOMS:
        for row in trajectory(rid):
            all_rows.append(row)
            by_action.setdefault(row["answer"], []).append(row)
    # Guarantee full coverage of every distinct action, then fill up to 24 evenly
    selected = []
    seen = set()
    for act in ("turn_left", "turn_right", "move_forward", "pick_up", "drop", "press", "done"):
        items = by_action.get(act, [])
        for row in items[:3]:
            key = (row["room_id"], row["ep"].steps)
            if key not in seen:
                seen.add(key)
                selected.append(row)
    for row in all_rows:
        if len(selected) >= 24:
            break
        key = (row["room_id"], row["ep"].steps)
        if key not in seen:
            seen.add(key)
            selected.append(row)
    return selected


def probe_states(rooms: tuple[str, ...] = EVAL_ROOMS) -> list[dict]:
    """Four key visual states per room: start, mid-approach, in-reach action, post-goal done."""
    out = []
    for rid in rooms:
        traj = trajectory(rid)
        n = len(traj)
        # Pick start (0), action milestone (pick_up/press/drop), mid, and terminal done (n-1)
        picks = [0]
        action_idx = [i for i, r in enumerate(traj) if r["answer"] in ("pick_up", "drop", "press")]
        if action_idx:
            picks.append(action_idx[0])
            picks.append(action_idx[-1])
        picks.append(n - 1)
        # Deduplicate and top up to exactly 4 states per room
        uniq = []
        for idx in picks:
            if idx not in uniq:
                uniq.append(idx)
        for idx in range(n):
            if len(uniq) == 4:
                break
            if idx not in uniq:
                uniq.append(idx)
        for idx in sorted(uniq[:4]):
            out.append(deepcopy(traj[idx]))
    return out
