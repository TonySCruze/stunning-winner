from pathlib import Path
import sys
from autoresearch.runner import read,save
from .model import ARMS
from .world import jobs
from .engine import probe_states,probe_outcome

def score_all(root):
    raw=read(root/"test.json")
    assert set(raw)==set(ARMS)
    out={}
    js=jobs("test")
    for arm in ARMS:
        d=raw[arm]
        worlds={}
        for j,e in zip(js,d["episodes"],strict=True):
            from .world import begin,advance
            s,c=begin(j)
            assert 1<=len(e["rows"])<=7
            for r in e["rows"]:
                assert not s.ended
                assert advance(s,c,r["text"],r["ended"])==r["outcome"]
                assert 0<r["tokens"]<=16
            assert e["completed"]==(s.ended and s.confirmed)
            assert e["premature"]==(e["rows"][-1]["outcome"]=="premature")
            assert s.ended or len(e["rows"])==7
            w=worlds.setdefault(j.world,dict(jobs=0,completed=0,premature=0,errors=0))
            w["jobs"]+=1
            w["completed"]+=e["completed"]
            w["premature"]+=e["premature"]
            w["errors"]+=sum(r["outcome"] in ("wrong","invalid","redundant","extra") for r in e["rows"])
        ps=d["probes"]
        states=probe_states()
        assert len(ps)==len(states)
        for row,r in zip(states,ps,strict=True):
            assert r["world"]==row["job"].world and r["step"]==row["step"]
            assert probe_outcome(row,r)==r["outcome"] and 0<r["tokens"]<=16
        out[arm]=dict(worlds=worlds,probe_correct=sum(r["outcome"]=="correct" for r in ps),
                      probe_count=len(ps),size=d["size"],seconds=d["seconds"],peak_bytes=d["peak_bytes"])
    return out

def summary(data,choices):
    def review(a): return data[a]["worlds"]["review"]["completed"]
    a,b=review("2b-trained"),review("2b-stock")
    lines=["# GENESIS-19R2 | Matched heuristic learning","","| Arm | Review | Practice | Probes |",
           "|---|---:|---:|---:|"]
    for arm,d in data.items():
        p=sum(v["completed"] for k,v in d["worlds"].items() if k!="review")
        lines.append(f'| {arm} | {d["worlds"]["review"]["completed"]}/4 | {p}/3 | {d["probe_correct"]}/{d["probe_count"]} |')
    lines.extend(["","Review counts complete held-out jobs including supported partial reports. Practice counts one job in each trained world. Probes count correct next actions on supplied states. Each arm uses the same jobs and probes.",
                  "","The registered 2B prediction requires more held-out completions than stock and at least three of four. The 0.8B comparisons separately measure the effect of continuing the existing lineage and fresh training."])
    def total(arm):
        return sum(w["completed"] for w in data[arm]["worlds"].values())
    fresh=total("08-trained")-total("08-stock")
    continued=total("08-lineage-trained")-total("08-lineage")
    lines.extend(["",f"Across seven jobs, fresh 0.8B training changed completions by {fresh:+d}.",
                  f"Continuing the 0.8B lineage changed completions by {continued:+d}.",
                  "These small differences compare one seed per initialization."])
    passed=a>b and a>=3
    return dict(passed=passed,brief=f"2B trained {a}/4 vs stock {b}/4 held-out review completions. Prediction {'passed' if passed else 'failed'}."),"\n".join(lines)

if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
