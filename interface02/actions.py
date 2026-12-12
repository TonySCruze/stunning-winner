from typing import Annotated, Literal
import re
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, ValidationError
from resourcechoice.runtime import RULE, follow, observe, run


class Action(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Answer(Action):
    action: Literal["ANSWER"]
    response: str = Field(min_length=1, pattern=r"^[^\r\n]+$")


class Ask(Action):
    action: Literal["ASK"]
    question: str = Field(min_length=1, pattern=r"^[^\r\n]+$")


Integer = Annotated[int, Field(ge=-9999, le=9999)]


class Calculate(Action):
    action: Literal["CALCULATE"]
    operation: Literal["add", "sub", "mul", "div"]
    operands: tuple[Integer, Integer]


SCHEMA = TypeAdapter(Annotated[Answer | Ask | Calculate, Field(discriminator="action")])
LABELS = tuple(SCHEMA.json_schema()["discriminator"]["mapping"])
OPERATIONS = Calculate.model_json_schema()["properties"]["operation"]["enum"]


def parse(raw):
    label, _, body = raw.strip().partition(" ")
    if label == "CALCULATE":
        op, *args = body.split()
        if any(not re.fullmatch(r"-?(0|[1-9][0-9]{0,3})", x) for x in args) or "\n" in body:
            raise ValueError("Use two integers in range.")
        data = dict(action=label, operation=op, operands=tuple(map(int, args)))
    else:
        data = {"action": label, "question" if label == "ASK" else "response": body}
    return SCHEMA.validate_python(data)


def interact(arm, q, generate, enabled=True):
    turns = []
    def ask(prompt, mode="free"):
        t = generate(prompt, mode)
        turns.append(dict(t, prompt=prompt, mode=mode))
        return t["text"].strip()

    if arm == "A":
        def original(prompt):
            ask(prompt)
            return turns[-1]
        state = run(original, q, enabled)
        return dict(turns=turns, observation=state["observation"], stop=state["stop"],
                    label=turns[0]["action"], raw=turns[0]["text"], final=turns[-1]["payload"])

    if arm == "D":
        label = ask(RULE + q + "\nChoose the action name only.", "label")
        if label == "CALCULATE":
            raw = label + " " + ask(RULE + q + "\nGive op a b only.", "args")
        else:
            task = "Ask for the missing detail." if label == "ASK" else "Answer briefly."
            raw = label + " " + ask(q + "\n" + task)
    else:
        raw = ask(RULE + q, "full" if arm == "C" else "free")
    state = dict(turns=turns, observation=None, stop="invalid", final="", raw=raw,
                 label=raw.partition(" ")[0])
    for attempt in range(2):
        try:
            if turns[-1]["capped"]:
                raise ValueError("Incomplete output")
            action = parse(raw)
            break
        except (ValueError, ValidationError) as error:
            turns[-1]["failure"] = str(error)
            if arm != "B" or attempt:
                return state
            raw = ask(RULE + q + "\nPrevious response: " + raw +
                      "\nInvalid format. Retry with one complete action using the schema above.")
            state.update(raw=raw, label=raw.partition(" ")[0])
    state["validated"] = action.model_dump(mode="json")
    if isinstance(action, Calculate):
        obs = state["observation"] = observe(raw.partition(" ")[2], enabled)
        if "error" in obs:
            state["stop"] = obs["error"]
            return state
        if arm == "D":
            final = "ANSWER " + ask(follow(q, raw, obs) + "\nAnswer briefly.")
        else:
            final = ask(follow(RULE + q, raw, obs), "answer" if arm == "C" else "free")
        try:
            action = parse(final)
            if not isinstance(action, Answer):
                return state
        except ValueError:
            return state
    if not turns[-1]["capped"]:
        state.update(stop=action.action, final=action.response if isinstance(action, Answer) else action.question)
    return state
