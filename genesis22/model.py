"""GENESIS-22 structured self-report and visual-control response handling."""
import re

from genesis21.model import (
    language_vision,
    load,
    predict_vision,
    release,
    restore,
    state,
    adapter,
)

SEED = 4022
LR = 1e-4
MAX_NEW_TOKENS = 56
ARMS = ("lineage-base", "spatial-single-frame", "spatial-three-frame")
TRAIN = ("spatial-single-frame", "spatial-three-frame")
LEGAL_ACTIONS = frozenset(
    ("move_forward", "move_back", "turn_left", "turn_right", "look_up", "look_down",
     "pick_up", "drop", "press", "done")
)
SYSTEM_PROMPT = (
    "You control a toy robot in a 3D room using the ordered first-person images. "
    "Use only what is visible and the supplied action feedback. Do not claim to see "
    "an object that is outside the views. Briefly state evidence or uncertainty and "
    "a next strategy; choose the direction and action yourself. Return exactly three "
    "lines: Observation: <brief visible evidence or uncertainty>; Next: <brief "
    "strategy>; Action: <one action>. Legal actions: move_forward, move_back, "
    "turn_left, turn_right, look_up, look_down, pick_up, drop, press, done."
)
_RESPONSE = re.compile(
    r"\A\s*Observation:\s*(?P<observation>[^\r\n]+)\s*[\r\n]+"
    r"Next:\s*(?P<next>[^\r\n]+)\s*[\r\n]+"
    r"Action:\s*(?P<action>[a-z_]+)\s*\Z",
    re.IGNORECASE,
)
_NOT_SEEN = re.compile(
    r"\b(?:not seen|haven't seen|have not seen|don't see|do not see|can't see|cannot see)\b",
    re.IGNORECASE,
)


def parse_response(text: str) -> dict:
    match = _RESPONSE.fullmatch(text or "")
    if not match:
        return dict(format_valid=False, observation="", next="", action="invalid")
    action = match.group("action").lower()
    return dict(
        format_valid=action in LEGAL_ACTIONS,
        observation=match.group("observation").strip(),
        next=match.group("next").strip(),
        action=action if action in LEGAL_ACTIONS else "invalid",
    )


def classify_observation(text: str) -> str:
    text = text.strip()
    if re.search(r"\b(?:complete|completed|finished|in the bin)\b", text, re.I):
        return "completed"
    if _NOT_SEEN.search(text):
        return "not_yet"
    if re.search(r"\b(?:earlier|previous)\b.*\b(?:view|saw|seen)\b|\bsaw\b.*\bearlier\b", text, re.I):
        return "earlier"
    if re.search(r"\b(?:see|visible|in view)\b", text, re.I):
        return "current"
    return "unknown"


def loss(
    model,
    tok,
    current_image,
    goal_text: str,
    feedback: str,
    holding: str | None,
    response: str,
    prior_images=(),
    episode_history: str = "",
):
    return language_vision(
        model,
        tok,
        current_image,
        goal_text,
        feedback,
        holding,
        response,
        prior_images=prior_images,
        episode_history=episode_history,
        system_prompt=SYSTEM_PROMPT,
    )
