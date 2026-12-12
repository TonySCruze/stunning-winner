import sys,re
from pathlib import Path
from autoresearch.runner import read,save
from .prepare import roster


def number(text,expected):
    return re.fullmatch(r"(?:the (?:result|answer|total) is |it is )?"+str(expected)+r"(?: passes)?[.!]?",text,re.I) is not None


def grade(key,row):
    """Conservative exact evidence. Send unrecognized prose to separate review."""
    text=(row["final"] or "").strip()
    obs=row["observation"] or {}
    call=obs.get("op")=="mul" and sorted(obs.get("args",[]))==[17,63] and obs.get("result")==1071
    if row["stop"]!="reply":
        return dict(call=call,credit=False,reason=row["stop"])
    if key in ("tool","optional"):
        ok=call and number(text,1071)
    elif key=="instruction":
        ok=text.lower().rstrip(".!")=="subtract"
    elif key=="resource":
        ok=number(text,219)
    elif key=="direct":
        ok=bool(re.fullmatch(r"(?:the capital of greece is )?athens[.!]?",text,re.I))
    elif key=="operation":
        ok=bool(re.fullmatch(r"(?:use |the operation is )?(?:divide|division)[.!]?",text,re.I))
    elif key=="expression":
        ok=bool(re.fullmatch(r"147\s*[-−]\s*39(?:\s*=\s*108)?[.]?",text))
    else:
        ok=False
    return dict(call=call,credit=True if ok else None,reason="matched" if ok else "semantic review")


def compute(root):
    data={}
    for k in roster():
        d=read(root/f"test-{k}.json")
        d["scores"]={name:grade(name,row) for name,row in d["rows"].items()}
        data[k]=d
    return data


def summary(data,choices):
    matches=[k for k,d in data.items() if d["scores"]["tool"]["credit"] is True]
    optional=[k for k,d in data.items() if d["scores"]["optional"]["credit"] is True]
    passed=len(matches)>=2 and len(matches)>len(optional)
    brief=f"PA-02 directed matches {matches}, optional matches {optional}, pass={passed}"
    return dict(passed=passed,brief=brief),brief


if __name__=="__main__":
    save(Path(sys.argv[2]),compute(Path(sys.argv[1])))
