import sys
from pathlib import Path
from random import Random
from autoresearch.runner import read,save
from lineage.store import Store,digest
from life.study import live,QUESTIONS
from naturalio.runtime import context
from .prepare import source
from .world import SEEDS,schedule,apply,run,replay,closing

ARMS = "ABCD"


def curriculum(k,origin,practice):
    replay(schedule(k,"practice"),origin["stock"],"A",practice)
    rows = []
    for day in practice:
        o = day["order"]
        if len(day["attempts"])<2:
            continue
        retry = day["attempts"][1]
        answer = f"Send {o['item']} to {o['roster'][o['team']]}"
        assert apply(o,retry["before"].copy(),dict(text=answer,capped=False),"D")[0]
        rows.append(dict(id=f"correction-{o['day']}",source="verified teacher retry",verified=True,
                         split="development",answer=answer,question=retry["messages"][1]["content"],
                         training_system=retry["messages"][0]["content"]))
    if not rows:
        raise ValueError("No practice failures to correct")
    rows += origin["lessons"]
    assert all(r["verified"] and r["split"]=="development" if "split" in r else r["verified"] for r in rows)
    assert len({r["question"] for r in rows})==len(rows)
    Random(SEEDS[k]).shuffle(rows)
    return rows


def fit(m,folder,k,origin,practice,path):
    from lineage.smollm import torch
    s = Store(folder/"D")
    rows = curriculum(k,origin,practice)
    if not s.manifest.exists():
        s.root.mkdir(parents=True,exist_ok=True)
        torch.manual_seed(SEEDS[k])
        m.systems = {r["question"]:r["training_system"] for r in rows}
        config = dict(steps=6*len(rows),learning_rate=.00012)
        out,costs = m.train(path,rows,config,folder)
        s.write(dict(parent=origin["parent"],sha=s.keep_checkpoint(out),rows=rows,config=config,costs=costs))
    assert s.read()["rows"]==rows
    return s.checkpoint(s.read()["sha"])


def probes(folder,k,arm,decide):
    file = folder/f"{arm}-skills.json"
    if not file.exists():
        save(file,{name:decide([dict(role="system",content=context(k.title(),True,live=True)),
                               dict(role="user",content=q)]) for name,q in QUESTIONS.items()})


def study(root,split):
    from recovery01.study import Recovery
    m = Recovery()
    for k in SEEDS:
        folder = root/k
        folder.mkdir(exist_ok=True)
        path,origin = source(k)
        assert origin==read(root/f"{k}.json")
        if split=="dev":
            practice = run(schedule(k,"practice"),origin["stock"],"A",live(m,path),folder/"practice.json")
            assert all(a["turn"]["seconds"]<60 for d in practice for a in d["attempts"])
        else:
            practice = read(folder/"practice.json")
            lock = read(Path("research/LIFE-02-choices.json"))[k]
            assert digest(folder/"D/lineage.json")==lock["manifest"]
        for arm in ARMS:
            checkpoint = path
            if arm=="D":
                checkpoint = (fit(m,folder,k,origin,practice,path) if split=="dev"
                              else Store(folder/"D").checkpoint(lock["sha"]))
            decide = live(m,checkpoint)
            run(schedule(k,split),closing(practice),arm,decide,folder/f"{split}-{arm}.json")
            if split=="dev" and arm in "AD":
                probes(folder,k,arm,decide)
            if arm=="D":
                # Independent counterfactual measurement, never fed into the lived journal.
                file = folder/f"{split}-paired.json"
                if not file.exists():
                    save(file,[decide(d["attempts"][1]["messages"])
                               for d in read(folder/f"{split}-A.json") if len(d["attempts"])==2])
            print(k,arm,split,flush=True)


if __name__=="__main__":
    root,split = Path(sys.argv[1]),sys.argv[2]
    if split=="verify":
        from .score import score
        score(root)
    else:
        assert split in ("dev","test")
        study(root,split)

