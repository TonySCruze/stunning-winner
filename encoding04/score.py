from .prepare import roster
import sys
from pathlib import Path
from statistics import mean,median
from collections import Counter,defaultdict
from autoresearch.runner import read,save
from .design import OPS,ARMS


def metrics(rows,cases):
    correct=0
    by_item=defaultdict(list)
    by_order=defaultdict(list)
    gold_probs=[]
    for r in rows:
        gold=cases[r["item"]][2]
        correct+=int(gold==r["selected"])
        gold_probs.append(r["probabilities"][gold])
        by_item[r["item"]].append(r)
        by_order[(r["item"],r["order"])].append(r)
    # Equal weight per mapping and order within each item.
    result=dict(n=len(rows),correct=correct,accuracy=correct/len(rows),
                mean_gold=mean(gold_probs),median_legal_mass=median(r["mass"] for r in rows),
                top_legal=sum(r["unmasked_top_id"] in r["ids"] for r in rows),
                operations=Counter(OPS[r["selected"]] for r in rows),
                tokens=Counter(r["token"] for r in rows),
                all_correct=sum(all(r["selected"]==cases[i][2] for r in group)
                                for i,group in by_item.items()))
    if rows[0]["arm"] in ("names","symbols","codes"):
        result["positions"]=Counter(str((r["selected"]-r["order"])%4+1) for r in rows)
    if rows[0]["arm"]=="codes":
        result["groups"]=len(by_order)
        for field in ("token","selected"):
            result["stable_"+field]=sum(len({r[field] for r in group})==1
                                         for group in by_order.values())
    return result


def compute(root):
    from .held import TEST
    data={}
    for key in roster():
        d=read(root/f"test-{key}.json")
        for kind in ("direct","scenario"):
            d[kind]={a:metrics([r for r in d["rows"] if r["kind"]==kind and r["arm"]==a],TEST)
                     for a in ARMS}
        data[key]=d
    return data


def summary(data,choices):
    flags={}
    for k,d in data.items():
        legacy=[r for r in d["rows"] if r["arm"]=="legacy" and r["kind"]=="scenario"]
        alt=[r for r in d["rows"] if r["arm"]=="mask_names" and r["kind"]=="scenario"]
        codes=d["scenario"]["codes"]
        flags[k]=dict(mask_sensitive=sum(x["selected"]!=y["selected"] for x,y in zip(legacy,alt))>=6,
                      code_sensitive=codes["stable_token"]>=24 and codes["stable_token"]>codes["stable_selected"],
                      useful_names=d["direct"]["names"]["correct"]>=12 and
                          d["scenario"]["names"]["correct"]>=24 and
                          d["scenario"]["names"]["accuracy"]-d["scenario"]["legacy"]["accuracy"]>=.15)
    passed=all(v["mask_sensitive"] and v["code_sensitive"] for v in flags.values())
    brief=f"MC-04 sensitivity pass={passed} {flags}"
    return dict(passed=passed,flags=flags,brief=brief),brief


if __name__=="__main__":
    save(Path(sys.argv[2]),compute(Path(sys.argv[1])))
