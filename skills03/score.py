import re
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from autoresearch.runner import read,save
from .tasks import SKILLS
from .prepare import roster


def target(call):
    op,a,b = call.split()
    a,b = int(a),int(b)
    return {"add":a+b,"sub":a-b,"mul":a*b,"div":Decimal(a)/b}[op]


def operands(raw,call):
    op,a,b = call.split()
    nums = raw.split()
    return nums==[a,b] or op in ("mul","add") and nums==[b,a]


def grade(row,item):
    skill = row["skill"]
    result = Counter()
    turns = row["turns"]
    capped = any(t["capped"] for t in turns)
    result.update(n=1,capped=capped,seconds=sum(t["seconds"] for t in turns),
                  inputs=sum(t["input_tokens"] for t in turns),
                  outputs=sum(t["generated_tokens"] for t in turns))
    if skill=="resource":
        ok = row["label"]==item[1]
    elif skill=="operation":
        ok = row["op"]==item[1].split()[0]
    elif skill=="arguments":
        ok = operands(row["operands"],item[1])
    else:
        text = row.get("final","")
        if skill=="combined":
            _,label,ref,unit = item
            selected = label==row["label"]
            result.update(selected=selected,called="call" in row,
                          unnecessary=row["label"]=="CALCULATE" and label!="CALCULATE",
                          failed="error" in row.get("observation",{}))
            if label=="ANSWER":
                body = text.partition(" ")[2].lower().strip().rstrip(".!")
                ok = selected and bool(re.fullmatch(ref,body))
            elif label=="ASK":
                ok = selected and text.endswith("?") and bool(re.search(r"\b(?:"+ref+r")\b",text,re.I))
            else:
                op = row.get("op")==ref.split()[0]
                args = operands(row.get("operands",""),ref)
                result.update(operation=op,arguments=args,correct_call=op and args)
                ok = selected and op and args
        else:
            _,ref,unit = item
            ok = True
        if unit:
            numeric = bool(text and row["turns"][-1]["mode"]=="quantity")
            value = numeric and Decimal(text.split()[0])==target(ref)
            right_unit = numeric and text.split()[-1]==unit
            result.update(value=value,unit=right_unit)
            ok = ok and value and right_unit
    result.update(correct=ok and not capped)
    return result


def collect(rows,items):
    total = Counter()
    for row,item in zip(rows,items,strict=True):
        assert row["question"]==item[0]
        total.update(grade(row,item))
    return total


def material(module,skill):
    if skill=="combined":
        return module.MIX
    return module.ROUTES if skill=="resource" else module.MATH


def compute(root):
    from . import held
    data = {}
    for key,sha in roster().items():
        data[key]={}
        for skill in (*SKILLS,"combined"):
            raw = read(root/f"test-{key}-{skill}.json")
            assert raw["sha"]==sha
            items = material(held,skill)
            raw["counts"] = collect(raw["rows"],items)
            for r,item in zip(raw["rows"],items,strict=True):
                r["scores"] = grade(r,item)
            data[key][skill]=raw
    return data


def summary(data,choices):
    counts = {k:[d[s]["counts"]["correct"] for s in (*SKILLS,"combined")] for k,d in data.items()}
    passed = all(r>=8 and o>=5 and a>=6 and v>=max(5,h+2) and c>=6 and
                 any(row["scores"]["correct"] and "call" in row for row in data[k]["combined"]["rows"])
                 for k,(r,o,a,h,v,c) in counts.items())
    brief = f"MC-03 pass={passed} route/op/args/hidden/visible/combined {counts}"
    return dict(passed=passed,brief=brief),brief


if __name__=="__main__":
    save(Path(sys.argv[2]),compute(Path(sys.argv[1])))
