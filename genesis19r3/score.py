from pathlib import Path
import sys
from autoresearch.runner import read,save
from genesis19.world import jobs,begin,advance
from genesis19r2.engine import probe_states,probe_outcome

def score_all(root):
    r=read(root/"test.json")
    worlds={}
    for j,e in zip(jobs("test"),r["episodes"],strict=True):
        s,c=begin(j)
        assert 1<=len(e["rows"])<=7
        for row in e["rows"]:
            assert not s.ended and 0<row["tokens"]<=16
            assert advance(s,c,row["text"],row["ended"])==row["outcome"]
        assert e["completed"]==(s.ended and s.confirmed)
        assert s.ended or len(e["rows"])==7
        w=worlds.setdefault(j.world,dict(jobs=0,completed=0,premature=0,errors=0))
        w["jobs"]+=1
        w["completed"]+=e["completed"]
        w["premature"]+=e["premature"]
        w["errors"]+=sum(x["outcome"] in ("wrong","invalid","redundant","extra") for x in e["rows"])
    states=probe_states()
    for s,p in zip(states,r["probes"],strict=True):
        assert probe_outcome(s,p)==p["outcome"] and 0<p["tokens"]<=16
    return dict(worlds=worlds,probe_correct=sum(p["outcome"]=="correct" for p in r["probes"]),
                probe_count=len(states),size=r["size"],seconds=r["seconds"],peak_bytes=r["peak_bytes"])

def summary(data,choices):
    ref=choices["reference"]
    a=data["worlds"]["review"]["completed"]
    b=ref["worlds"]["review"]["completed"]
    lines=["# GENESIS-19R3 | Native adapter diagnostic","",
           "| Arm | Review | Practice | Probes |","|---|---:|---:|---:|"]
    for name,r in (("Native stock",ref),("Native trained adapter",data)):
        practice=sum(w["completed"] for k,w in r["worlds"].items() if k!="review")
        lines.append(f'| {name} | {r["worlds"]["review"]["completed"]}/4 | {practice}/3 | {r["probe_correct"]}/{r["probe_count"]} |')
    lines.extend(["","Review counts four jobs. Practice counts three jobs. Probes count correct actions on 13 supplied states. Both arms use the same previously evaluated jobs. The trained adapter was fixed before those outcomes.",
                  "","This is an exploratory comparison. The adapter was trained on a quantized backbone and applied to native BF16 for inference."])
    return dict(passed=a>=3 and a>b,brief=f"Native trained {a}/4 vs stock {b}/4 review jobs."),"\n".join(lines)

if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
