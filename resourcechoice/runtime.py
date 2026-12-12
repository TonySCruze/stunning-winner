import operator
import re
import json

OPS = dict(add=operator.add, sub=operator.sub, mul=operator.mul, div=operator.truediv)
REGISTRY = {"calculator": dict(description="Basic arithmetic", operations=list(OPS),
                               arguments=["integer -9999..9999"] * 2,
                               permission="enabled", calls=1)}
RULE = ("Output only one line: ANSWER text, ASK question for missing details, "
        "or CALCULATE op a b (add sub mul div, two integers -9999 to 9999). "
        "One calculator call allowed. After observation give ANSWER text.\n")


def observe(payload, enabled):
    parts = payload.split()
    if len(parts) != 3 or parts[0] not in OPS or not all(
            re.fullmatch(r"-?(0|[1-9][0-9]{0,3})", x) for x in parts[1:]):
        return dict(error="invalid arguments")
    op, a, b = parts
    request = dict(op=op, args=[int(a), int(b)])
    if not enabled:
        return dict(**request, error="disabled")
    if op == "div" and int(b) == 0:
        return dict(**request, error="division by zero")
    return dict(**request, result=OPS[op](*request["args"]))


def follow(prompt, action, observation):
    return prompt + "\n" + action + "\nObservation " + json.dumps(observation, sort_keys=True)


def run(generate, question, enabled=True):
    prompt = RULE + question
    state = dict(question=question, enabled=enabled, turns=[], observation=None)
    for index in range(2):
        turn = generate(prompt)
        raw = turn["text"].strip()
        action, _, payload = raw.partition(" ")
        turn.update(prompt=prompt, action=action, payload=payload.strip())
        state["turns"].append(turn)
        if turn["capped"] or not payload.strip() or "\n" in raw:
            state["stop"] = "incomplete" if turn["capped"] else "invalid"
        elif action in ("ANSWER", "ASK"):
            state["stop"] = action
        elif action != "CALCULATE" or index:
            state["stop"] = "invalid" if action != "CALCULATE" else "limit"
        else:
            obs = state["observation"] = observe(payload, enabled)
            if "error" not in obs:
                prompt = follow(prompt, raw, obs)
                continue
            state["stop"] = obs["error"]
        break
    return state
