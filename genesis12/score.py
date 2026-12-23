from pathlib import Path
import sys
from autoresearch.runner import read,save
from .world import cases,initial,decision,apply
from .interaction import summarize,TURNS


def score_all(root):
    raw=read(root/"test.json")
    cs=list(cases("test"))
    out={}
    for arm in ("reference","language","jepa"):
        data=raw[arm]
        total=summarize(cs,data["probes"])
        assert total==data["metrics"]
        groups={}
        for kind in dict.fromkeys(c.kind for c in cs):
            idx=[i for i,c in enumerate(cs) if c.kind==kind]
            groups[kind]=summarize([cs[i] for i in idx],
                dict(rows=[data["probes"]["rows"][i] for i in idx],seconds=0))
        jobs=[]
        for job in data["jobs"]:
            c=cs[job["index"]]
            chat,event=initial(c)
            rows=job["result"]["rows"]
            completed=premature=False
            for i,row in enumerate(rows):
                outcome=decision(c,event,row["text"],row["ended"])
                assert outcome==row["outcome"]
                if row["ended"] and row["text"].strip().lower().rstrip(".!")=="done":
                    completed=event=="placed"
                    premature=not completed
                    assert i==len(rows)-1
                    break
                if event=="placed":
                    assert i==len(rows)-1
                    break
                event,_=apply(chat,c,row["text"],row["ended"])
            assert 1<=len(rows)<=TURNS
            assert completed==job["result"]["completed"] and premature==job["result"]["premature"]
            jobs.append(dict(completed=completed,premature=premature,calls=len(rows),
                             tokens=sum(r["tokens"] for r in rows)))
        out[arm]=dict(total=total,by_kind=groups,jobs=jobs)
    return out


def summary(data,choices):
    j=data["jepa"]; l=data["language"]; r=data["reference"]
    passed=(j["total"]["correct"]>l["total"]["correct"] and
            j["total"]["correct"]>=r["total"]["correct"] and
            j["total"]["premature"]<=l["total"]["premature"] and
            sum(x["completed"] for x in j["jobs"])>=sum(x["completed"] for x in l["jobs"]))
    lines=["# GENESIS-12 protected outcomes","",
           "| Arm | Correct | Premature | Extra after completion | Other wrong | Jobs complete |",
           "|---|---:|---:|---:|---:|---:|"]
    for arm,d in data.items():
        m=d["total"]
        lines.append(f'| {arm} | {m["correct"]} | {m["premature"]} | {m["extra"]} | {m["wrong"]} | {sum(x["completed"] for x in d["jobs"])} |')
    lines.extend(["","Legend: Correct, premature, extra and other wrong count first actions across 36 protected state probes. Jobs complete counts placement followed by Done within four turns across six protected rollouts."])
    return dict(passed=passed,brief=f'JEPA {j["total"]["correct"]}/36, language {l["total"]["correct"]}/36, reference {r["total"]["correct"]}/36. Prediction {"passed" if passed else "failed"}.'),"\n".join(lines)


if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
