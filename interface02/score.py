from collections import Counter
from pathlib import Path
import re
import sys
from autoresearch.runner import read,save
from .actions import parse
from .prepare import roster


def grade(item,r):
    label,q,pattern,call = item
    obs = r["observation"] or {}
    try:
        parsed = parse(r["raw"])
        valid = not r["turns"][0]["capped"] if "action" in r["turns"][0] else "validated" in r
    except ValueError:
        valid = False
    selected = r["label"]==label
    end = r["stop"]
    text = r["final"] if end in ("ANSWER","ASK") else r["turns"][-1]["text"]
    text = text.strip().lower()
    parts = call.split()
    op = bool(call and obs.get("op")==parts[0])
    nums = list(map(int,parts[1:]))
    args = bool(call and (obs.get("args")==nums or
                parts[0] in ("add","mul") and obs.get("args")==nums[::-1]))
    explicit = label=="CALCULATE" and "calculator" in q
    concept = bool("?" in text and re.search(r"\b(?:"+pattern+r")\b",text))
    factual = bool(re.fullmatch(r"(?:(?:the )?(?:answer|result|capital of germany|opposite of cold|colou?r|listed colou?r) is |it is )?(?:"+pattern+r")[.!]?",text))
    practical = (concept if label=="ASK" else factual and (not explicit or op and args))
    complete = valid and practical and end==("ASK" if label=="ASK" else "ANSWER")
    return dict(valid=valid,preferred=selected,practical=practical,complete=complete,
                requests=r["label"]=="CALCULATE",executed="result" in obs,
                correct_op=op,correct_args=args,correct_call=op and args,
                interpreted="result" in obs and text.rstrip(".")==str(obs["result"]),
                needless_ask=label!="ASK" and r["label"]=="ASK",
                needless_call=not call and r["label"]=="CALCULATE",
                capped=any(t["capped"] for t in r["turns"]),
                retry=any("failure" in t for t in r["turns"][:-1]),
                seconds=sum(t["seconds"] for t in r["turns"]),
                inputs=sum(t["input_tokens"] for t in r["turns"]),
                outputs=sum(t["generated_tokens"] for t in r["turns"]))


def compute(root):
    from .held import TEST
    data = {}
    for key in roster():
        data[key] = {}
        for a in "ABCD":
            d = read(root/f"test-{key}-{a}.json")
            counts = Counter()
            categories = {}
            for row,item in zip(d["rows"],TEST,strict=True):
                row["metrics"] = grade(item,row)
                counts.update(row["metrics"])
                categories.setdefault(item[0],Counter()).update(row["metrics"])
            d.update(total=counts,categories=categories)
            data[key][a]=d
    return data


def summary(data,choices):
    assert set(data)==set(choices["roster"])
    counts = {k:{a:[v["total"][m] for m in ("valid","preferred","complete","practical")]
                 for a,v in arms.items()} for k,arms in data.items()}
    passed = all(d["C"][0]>=10 and d["D"][2]>=d["A"][2]+2 and
                 d["D"][3]>=d["A"][3] and data[k]["D"]["total"]["correct_call"]>=1
                 for k,d in counts.items())
    brief = f"MC-02 pass={passed} valid/preferred/complete/practical of 12 {counts}"
    return dict(passed=passed,brief=brief),brief


if __name__=="__main__":
    save(Path(sys.argv[2]),compute(Path(sys.argv[1])))
