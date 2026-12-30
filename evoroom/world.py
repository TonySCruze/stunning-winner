"""Deterministic playroom state and toy-shaped action space for EvoRoom v0."""
from dataclasses import dataclass, field, asdict
from pathlib import Path
import json
import math
import time
import hashlib

ROOM_HALF = 4.0
WALL_MARGIN = 0.45
STEP_DIST = 0.55
TURN_DEG = 30.0
REACH_DIST = 1.35
LOOK_MIN = -35.0
LOOK_MAX = 35.0

COLORS = {
    "red": [0.90, 0.24, 0.22],
    "blue": [0.20, 0.48, 0.92],
    "yellow": [0.95, 0.78, 0.18],
    "green": [0.22, 0.74, 0.36],
}

ACTIONS = (
    "move_forward",
    "move_back",
    "turn_left",
    "turn_right",
    "look_up",
    "look_down",
    "pick_up",
    "drop",
    "press",
    "say",
    "done",
)


@dataclass
class Obj:
    id: str
    kind: str  # block | bin | button | table
    color: str
    x: float
    y: float
    z: float
    size: float = 0.42
    held: bool = False
    pressed: bool = False


@dataclass
class Agent:
    x: float = 0.0
    y: float = 0.55
    z: float = 2.1
    yaw_deg: float = 0.0   # 0 faces -Z (north wall)
    pitch_deg: float = -8.0
    holding: str | None = None


@dataclass
class Episode:
    layout_id: str
    split: str  # practice | dev | protected
    goal_text: str
    goal_type: str  # block_in_bin | press_button
    target_block: str | None = None
    target_bin: str | None = None
    target_button: str | None = None
    agent: Agent = field(default_factory=Agent)
    objects: list[Obj] = field(default_factory=list)
    steps: int = 0
    max_steps: int = 24
    done: bool = False
    success: bool = False
    last_feedback: str = "Ready."
    last_say: str = ""
    trace: list[dict] = field(default_factory=list)


def make_layout(layout_id: str = "practice-1") -> Episode:
    if layout_id == "practice-1":
        objs = [
            Obj("red_block", "block", "red", -1.4, 0.21, -0.3, 0.42),
            Obj("yellow_block", "block", "yellow", 1.8, 0.21, 0.8, 0.42),
            Obj("blue_bin", "bin", "blue", 1.5, 0.18, -2.0, 0.78),
            Obj("green_button", "button", "green", -1.9, 0.55, -2.3, 0.46),
            Obj("table", "table", "yellow", 0.0, 0.30, -3.1, 1.15),
        ]
        ep = Episode(
            layout_id=layout_id,
            split="practice",
            goal_text="Find the red block, pick it up, drop it in the blue bin, then say done.",
            goal_type="block_in_bin",
            target_block="red_block",
            target_bin="blue_bin",
            agent=Agent(x=0.0, y=0.55, z=2.1, yaw_deg=0.0, pitch_deg=-8.0),
            objects=objs,
        )
    elif layout_id == "practice-2":
        objs = [
            Obj("red_block", "block", "red", 1.6, 0.21, 0.5, 0.42),
            Obj("blue_block", "block", "blue", -1.7, 0.21, -0.8, 0.42),
            Obj("green_bin", "bin", "green", -1.5, 0.18, -2.2, 0.78),
            Obj("green_button", "button", "green", 1.9, 0.55, -2.1, 0.46),
            Obj("table", "table", "yellow", 0.0, 0.30, -3.1, 1.15),
        ]
        ep = Episode(
            layout_id=layout_id,
            split="practice",
            goal_text="Walk over and press the green button, then say done.",
            goal_type="press_button",
            target_button="green_button",
            agent=Agent(x=-0.3, y=0.55, z=2.2, yaw_deg=15.0, pitch_deg=-6.0),
            objects=objs,
        )
    elif layout_id == "dev-1":
        objs = [
            Obj("yellow_block", "block", "yellow", 1.3, 0.21, -0.6, 0.42),
            Obj("blue_block", "block", "blue", -1.8, 0.21, 0.9, 0.42),
            Obj("red_bin", "bin", "red", -1.6, 0.18, -2.0, 0.78),
            Obj("green_button", "button", "green", 2.1, 0.55, -2.4, 0.46),
            Obj("table", "table", "yellow", 0.2, 0.30, -3.2, 1.15),
        ]
        ep = Episode(
            layout_id=layout_id,
            split="dev",
            goal_text="Pick up the yellow block, place it in the red bin, then say done.",
            goal_type="block_in_bin",
            target_block="yellow_block",
            target_bin="red_bin",
            agent=Agent(x=0.2, y=0.55, z=2.0, yaw_deg=-10.0, pitch_deg=-8.0),
            objects=objs,
        )
    elif layout_id == "protected-1":
        # Held-out room configuration for future GENESIS-21 evaluation.
        objs = [
            Obj("blue_block", "block", "blue", 2.0, 0.21, 1.2, 0.42),
            Obj("red_block", "block", "red", -2.1, 0.21, 0.2, 0.42),
            Obj("yellow_bin", "bin", "yellow", -0.2, 0.18, -2.3, 0.78),
            Obj("green_button", "button", "green", -2.2, 0.55, -2.1, 0.46),
            Obj("table", "table", "yellow", 2.0, 0.30, -2.9, 1.15),
        ]
        ep = Episode(
            layout_id=layout_id,
            split="protected",
            goal_text="Find the blue block, pick it up, drop it in the yellow bin, then say done.",
            goal_type="block_in_bin",
            target_block="blue_block",
            target_bin="yellow_bin",
            agent=Agent(x=-0.9, y=0.55, z=2.4, yaw_deg=25.0, pitch_deg=-8.0),
            objects=objs,
        )
    else:
        raise ValueError(f"Unknown layout: {layout_id}")
    return ep


LAYOUTS = ("practice-1", "practice-2", "dev-1", "protected-1")


def _dist_xz(ax: float, az: float, bx: float, bz: float) -> float:
    return math.hypot(ax - bx, az - bz)


def _clamp_room(v: float) -> float:
    limit = ROOM_HALF - WALL_MARGIN
    return max(-limit, min(limit, v))


def _obj_by_id(ep: Episode, oid: str | None) -> Obj | None:
    if not oid:
        return None
    for o in ep.objects:
        if o.id == oid:
            return o
    return None


def _forward_vec(yaw_deg: float) -> tuple[float, float]:
    rad = math.radians(yaw_deg)
    return (-math.sin(rad), -math.cos(rad))


def _sync_held(ep: Episode) -> None:
    if not ep.agent.holding:
        return
    o = _obj_by_id(ep, ep.agent.holding)
    if not o:
        ep.agent.holding = None
        return
    fx, fz = _forward_vec(ep.agent.yaw_deg)
    o.x = ep.agent.x + fx * 0.65
    o.z = ep.agent.z + fz * 0.65
    o.y = 0.48


def check_goal(ep: Episode) -> bool:
    if ep.goal_type == "block_in_bin":
        blk = _obj_by_id(ep, ep.target_block)
        bn = _obj_by_id(ep, ep.target_bin)
        if not blk or not bn or blk.held:
            return False
        return _dist_xz(blk.x, blk.z, bn.x, bn.z) <= bn.size * 0.72
    if ep.goal_type == "press_button":
        btn = _obj_by_id(ep, ep.target_button)
        return bool(btn and btn.pressed)
    return False


def parse_action(raw: str) -> tuple[str, str]:
    text = (raw or "").strip()
    if not text:
        return ("invalid", "")
    low = text.lower().rstrip(".!")
    for name in ("move_forward", "move_back", "turn_left", "turn_right", "look_up", "look_down", "pick_up", "drop", "press", "done"):
        if low == name or low.replace(" ", "_") == name:
            return (name, "")
    if low.startswith("say "):
        return ("say", text[4:].strip())
    if low.startswith("action:"):
        return parse_action(text.split(":", 1)[1])
    aliases = {
        "forward": "move_forward",
        "walk forward": "move_forward",
        "back": "move_back",
        "backward": "move_back",
        "left": "turn_left",
        "right": "turn_right",
        "pickup": "pick_up",
        "pick": "pick_up",
        "grab": "pick_up",
        "put down": "drop",
        "release": "drop",
        "push": "press",
        "finish": "done",
    }
    if low in aliases:
        return (aliases[low], "")
    return ("invalid", text)


def step_episode(ep: Episode, raw_action: str, meta: dict | None = None) -> dict:
    if ep.done:
        return {"ok": False, "feedback": "Episode already ended.", "state": snapshot(ep)}
    action, arg = parse_action(raw_action)
    ep.steps += 1
    fx, fz = _forward_vec(ep.agent.yaw_deg)
    feedback = ""
    ok = True

    if action == "move_forward":
        ep.agent.x = _clamp_room(ep.agent.x + fx * STEP_DIST)
        ep.agent.z = _clamp_room(ep.agent.z + fz * STEP_DIST)
        feedback = "Moved forward."
    elif action == "move_back":
        ep.agent.x = _clamp_room(ep.agent.x - fx * STEP_DIST)
        ep.agent.z = _clamp_room(ep.agent.z - fz * STEP_DIST)
        feedback = "Moved back."
    elif action == "turn_left":
        ep.agent.yaw_deg = (ep.agent.yaw_deg + TURN_DEG) % 360.0
        feedback = f"Turned left (yaw {ep.agent.yaw_deg:.0f}°)."
    elif action == "turn_right":
        ep.agent.yaw_deg = (ep.agent.yaw_deg - TURN_DEG) % 360.0
        feedback = f"Turned right (yaw {ep.agent.yaw_deg:.0f}°)."
    elif action == "look_up":
        ep.agent.pitch_deg = min(LOOK_MAX, ep.agent.pitch_deg + 10.0)
        feedback = f"Looking up (pitch {ep.agent.pitch_deg:.0f}°)."
    elif action == "look_down":
        ep.agent.pitch_deg = max(LOOK_MIN, ep.agent.pitch_deg - 10.0)
        feedback = f"Looking down (pitch {ep.agent.pitch_deg:.0f}°)."
    elif action == "pick_up":
        if ep.agent.holding:
            ok = False
            feedback = f"Already holding {ep.agent.holding}."
        else:
            candidates = [
                o for o in ep.objects
                if o.kind == "block" and _dist_xz(ep.agent.x, ep.agent.z, o.x, o.z) <= REACH_DIST
            ]
            if not candidates:
                ok = False
                feedback = "No block within reach."
            else:
                target = min(candidates, key=lambda o: _dist_xz(ep.agent.x, ep.agent.z, o.x, o.z))
                target.held = True
                ep.agent.holding = target.id
                feedback = f"Picked up {target.id}."
    elif action == "drop":
        if not ep.agent.holding:
            ok = False
            feedback = "Not holding anything."
        else:
            blk = _obj_by_id(ep, ep.agent.holding)
            ep.agent.holding = None
            if blk:
                blk.held = False
                blk.x = _clamp_room(ep.agent.x + fx * 0.65)
                blk.z = _clamp_room(ep.agent.z + fz * 0.65)
                blk.y = blk.size / 2.0
                bins = [o for o in ep.objects if o.kind == "bin" and _dist_xz(blk.x, blk.z, o.x, o.z) <= o.size * 0.72]
                if bins:
                    bn = bins[0]
                    blk.x, blk.z, blk.y = bn.x, bn.z, 0.24
                    feedback = f"Dropped {blk.id} inside {bn.id}."
                else:
                    feedback = f"Dropped {blk.id} on the floor."
    elif action == "press":
        btns = [o for o in ep.objects if o.kind == "button" and _dist_xz(ep.agent.x, ep.agent.z, o.x, o.z) <= REACH_DIST]
        if not btns:
            ok = False
            feedback = "No button within reach."
        else:
            btns[0].pressed = True
            feedback = f"Pressed {btns[0].id}."
    elif action == "say":
        ep.last_say = arg
        feedback = f'Said: "{arg}"'
    elif action == "done":
        ep.done = True
        ep.success = check_goal(ep)
        feedback = "Goal complete!" if ep.success else "Stopped early — goal not yet complete."
    else:
        ok = False
        feedback = f"Unrecognized action: {raw_action!r}"

    _sync_held(ep)
    if not ep.done and ep.steps >= ep.max_steps:
        ep.done = True
        ep.success = check_goal(ep)
        feedback += " (Step limit reached.)"

    ep.last_feedback = feedback
    entry = {
        "step": ep.steps,
        "t": round(time.time(), 3),
        "raw": raw_action,
        "action": action,
        "arg": arg,
        "ok": ok,
        "feedback": feedback,
        "agent": asdict(ep.agent),
        "objects": [asdict(o) for o in ep.objects],
        "goal_met": check_goal(ep),
    }
    if meta:
        entry["meta"] = meta
    ep.trace.append(entry)
    return {"ok": ok, "feedback": feedback, "state": snapshot(ep)}


def snapshot(ep: Episode) -> dict:
    return {
        "layout_id": ep.layout_id,
        "split": ep.split,
        "goal_text": ep.goal_text,
        "goal_type": ep.goal_type,
        "goal_met": check_goal(ep),
        "room_half": ROOM_HALF,
        "agent": asdict(ep.agent),
        "objects": [asdict(o) for o in ep.objects],
        "steps": ep.steps,
        "max_steps": ep.max_steps,
        "done": ep.done,
        "success": ep.success,
        "last_feedback": ep.last_feedback,
        "last_say": ep.last_say,
    }


def save_replay(ep: Episode, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    name = f"{stamp}-{ep.layout_id}-{ep.split}.json"
    path = out_dir / name
    payload = {
        "format": "evoroom-replay-v0",
        "layout_id": ep.layout_id,
        "split": ep.split,
        "goal_text": ep.goal_text,
        "done": ep.done,
        "success": ep.success,
        "steps": ep.steps,
        "trace": ep.trace,
    }
    path.write_text(json.dumps(payload, indent=2), encoding="utf8")
    return path


def frame_sha(raw_bytes: bytes) -> str:
    return hashlib.sha256(raw_bytes).hexdigest()
