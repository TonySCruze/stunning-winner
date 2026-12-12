import re
import sys
from pathlib import Path
from collections import Counter
from autoresearch.runner import read, save


def grade(item, trace):
    preferred, _, expected, call = item
    first, last = trace["turns"][0], trace["turns"][-1]
    action = first["action"]
    obs = trace["observation"] or {}
    stop = trace["stop"]
    ask = preferred == "ASK"
    tool = preferred == "CALCULATE"
    valid = "op" in obs
    args = call.split()
    operation = bool(call and valid and obs["op"] == args[0])
    numbers = list(map(int, args[1:]))
    arguments = bool(call and valid and (obs["args"] == numbers or
                     (args[0] in ("add", "mul") and obs["args"] == numbers[::-1])))
    exact = lambda s: s.strip().rstrip(".!").lower() == expected.lower()
    answer = not ask and stop == "ANSWER" and exact(last["payload"])
    simple = not tool and bool(call)
    explicit = tool and "calculator" in item[1].lower()
    clarification = bool(ask and stop == "ASK" and first["payload"].endswith("?")
                         and re.search(expected, first["payload"], re.I))
    selected = (action == preferred or (simple and action == "CALCULATE") or
                (tool and not explicit and action == "ANSWER"))
    complete = clarification or (answer and (not explicit or operation and arguments))
    return dict(selected=selected, preferred=action == preferred, complete=complete,
                answer=answer, clarified=clarification, needless_ask=not ask and action == "ASK",
                needless_call=not tool and not simple and action == "CALCULATE",
                requested=action == "CALCULATE", valid=valid, executed="result" in obs,
                operation=operation, arguments=arguments, correct_call=operation and arguments,
                interpreted="result" in obs and stop == "ANSWER" and
                    last["payload"].rstrip(".") == str(obs["result"]),
                invalid=stop in ("invalid", "limit", "invalid arguments"), incomplete=stop == "incomplete",
                review=not complete and stop in ("ASK", "ANSWER", "invalid"))


def compute(root):
    from .held import TEST
    data = {}
    for name in ("parent", "willow", "alder"):
        raw = read(root / (name + ".json"))
        data[name] = raw
        for mode in ("on", "off"):
            counts = Counter()
            groups = {}
            for item, row in zip(TEST, raw["results"], strict=True):
                trace = row[mode]
                scores = grade(item, trace)
                row[mode + "_scores"] = scores
                counts.update(scores)
                groups.setdefault(item[0], Counter()).update(scores)
                for turn in trace["turns"]:
                    counts.update({k:turn[k] for k in ("seconds","input_tokens","generated_tokens")})
            raw[mode] = dict(total=counts, categories=groups)
    return data


def summary(data, choices):
    base = data["parent"]["on"]["total"]
    passed = True
    for key, choice in choices.items():
        item = data[key]["on"]
        total = item["total"]
        passed &= (choice["status"] == "accepted" and total["preferred"] >= max(12, base["preferred"]+3)
                   and total["complete"] >= base["complete"]+3 and total["correct_call"] >= 2
                   and all(g["complete"] >= 2 for g in item["categories"].values()))
    brief = "MC-01 pass=" + str(passed) + " preferred / complete out of 18 " + str({
        k:[v["on"]["total"][m] for m in ("preferred","complete")] for k,v in data.items()})
    return dict(passed=passed, brief=brief), brief


if __name__ == "__main__":
    save(Path(sys.argv[2]), compute(Path(sys.argv[1])))
