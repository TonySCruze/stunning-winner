from pathlib import Path
import sys,re
from statistics import median
from autoresearch.runner import read,save
from .prepare import roster
from .design import classify


def compute(root):
    from .held import TEST,OBS
    data={}
    for k in roster():
        d=read(root/f"test-{k}.json")
        d["scores"]={}
        for kind in ("direct","story","observation"):
            groups=d["scores"][kind]={}
            for r in d["rows"]:
                if r["kind"]!=kind:
                    continue
                g=groups.setdefault(r["arm"],dict(n=0,free=0,capped=0))
                g["n"]+=1
                g["capped"]+=int(r["capped"])
                if kind=="observation":
                    _,value,unit=OBS[r["index"]]
                    numbers=re.findall(r"-?\d+(?:\.\d+)?",r["text"].rstrip("."))
                    ok=numbers==[str(value)] and not r["capped"]
                    g["number"]=g.get("number",0)+int(ok)
                    g["free"]+=int(ok and unit in r["text"].lower())
                else:
                    gold=TEST[r["index"]][2]
                    g["free"]+=int(not r["capped"] and classify(r["text"])==gold)
                    for mode in ("bare","spaced","names","nouns"):
                        g[mode]=g.get(mode,0)+int(r[mode]["choice"]==gold)
                        g.setdefault(mode+"_mass",[]).append(r[mode]["mass"])
            for g in groups.values():
                for name in list(g):
                    if name.endswith("_mass"):
                        g[name]=median(g[name])
        data[k]=d
    return data


def summary(data,choices):
    flags={}
    for key,d in data.items():
        direct,story=d["scores"]["direct"],d["scores"]["story"]
        flags[key]=dict(boundary=story["letters"]["bare_mass"]>=10*story["letters"]["spaced_mass"],
                        plain=direct["plain"]["free"]>=3 and story["plain"]["free"]>=4 and
                        story["plain"]["free"]>=story["legacy"]["free"]+2)
    passed=all(flags[k]["plain"] for k in ("stock","parent"))
    brief=f"PA-01 prompt rescue={passed} {flags}"
    return dict(passed=passed,flags=flags,brief=brief),brief


if __name__=="__main__":
    save(Path(sys.argv[2]),compute(Path(sys.argv[1])))
