import re,sys
from collections import Counter
from pathlib import Path
from autoresearch.runner import read,save
from .material import SEEDS


def grade(item,row):
    family,_,_,pattern=item
    text=(row["final"] or "").strip().lower()
    obs=row["observation"] or {}
    if family=="tool":
        args,op=([29,53],"mul") if pattern=="1537" else ([154,367],"add")
        ok=(obs.get("op")==op and sorted(obs["args"])==args and
            obs.get("result")==int(pattern) and text.rstrip(".")==f"the result is {pattern}")
    elif family=="clarify":
        ok=text.endswith("?") and bool(re.search(pattern,text)) and not re.search(r"\d",text)
    else:
        ok=bool(re.fullmatch(pattern,text.rstrip(".!")))
    return dict(correct=bool(ok and row["stop"]=="reply"),
                intrusion=bool(family!="tool" and re.search(r"\b(calculat\w*|calculus)\b",row["turns"][0]["text"],re.I)),
                capped=row["stop"]=="incomplete",executed="result" in obs)


def paired(a,b,c):
    def indices(predicate):
        return [i for i,flags in enumerate(zip(a,b,c,strict=True),1) if predicate(*flags)]
    return dict(regressed=indices(lambda x,y,z:x and not y),
                recovered=indices(lambda x,y,z:x and not y and z),
                gained=indices(lambda x,y,z:not y and z),
                lost=indices(lambda x,y,z:y and not z))


def compute(root):
    from .held import CASES
    data={}
    for k in SEEDS:
        d={}
        outcomes=[]
        for phase in ("inherited","before","after"):
            r=read(root/f"{k}-{phase}-test.json")
            counts=Counter()
            groups={}
            flags=[]
            for item,row in zip(CASES,r["rows"],strict=True):
                assert row["question"]==item[2]
                row["score"]=grade(item,row)
                counts.update(row["score"])
                flags.append(row["score"]["correct"])
                groups.setdefault(item[0],Counter()).update(row["score"])
                for turn in row["turns"]:
                    counts.update({x:turn[x] for x in ("seconds","input_tokens","generated_tokens")})
            outcomes.append(flags)
            d[phase]=dict(**r,counts=counts,groups=groups)
        d["changes"]=paired(*outcomes)
        d["native"]=read(root/f"{k}-native.json")
        data[k]=d
    return data


def summary(data,choices):
    passed=True
    details={}
    for k,d in data.items():
        changes=d["changes"]
        before=d["before"]["counts"]
        after=d["after"]["counts"]
        improved=(after["correct"]-before["correct"]>=3 and len(changes["recovered"])>=2
                  and len(changes["lost"])<=1 and after["intrusion"]<before["intrusion"])
        passed &= improved and d["native"]["status"]=="accepted"
        details[k]=[d["inherited"]["counts"]["correct"],before["correct"],after["correct"],
                    len(changes["recovered"]),improved,d["native"]["status"]]
    brief=f"RC-01 pass={passed} inherited/before/after/recovered/functional/native {details}"
    return dict(passed=passed,brief=brief),brief


if __name__=="__main__":
    save(Path(sys.argv[2]),compute(Path(sys.argv[1])))
