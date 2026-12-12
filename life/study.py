import random
import sys
from pathlib import Path
from autoresearch.runner import read, save
from lineage.store import Store, digest
from lineage.practice import Practice
from naturalio.runtime import context, generator
from .prepare import SEEDS, parent, check
from .world import run, schedule, execute, replay

ARMS = "ABCD"
QUESTIONS = {
    "instruction":"Reply with the word garden.",
    "clarification":"I bought 7 notebooks. What was the total price?",
    "operation":"I split 72 pears evenly among 6 groups. Which operation gives each group's share?",
    "incidental":"What is the capital of Italy?"
}


def lessons(k, log, arm):
    assert arm in "CD" and [d["order"] for d in replay(log)] == list(schedule(SEEDS[k],1,4))
    rows = []
    for d, target in zip(log, ["Send paper to east","Send ink to west","Send paper to west","Send ink to east"]):
        a = d["attempts"][0]
        assert execute(d["order"],(log[d["order"]["day"]-2]["closing"].copy() if d["order"]["day"] > 1 else {}) | {d["order"]["item"]:2},
                       dict(text=target,capped=False)) == "Delivered."
        rows.append(dict(id="dispatch-"+str(d["order"]["day"]), verified=True,
                         source="teacher demonstration" if d["done"] else "teacher correction",
                         question=a["messages"][1]["content"], training_system=a["messages"][0]["content"],
                         answer=target, split="development"))
    if arm == "D":
        state = check(k)
        state["active"] = parent(k)[1]["anchor"]["after"]
        pool = ["rc01-12","rc01-15"]
        # Study-local historical replay pool, independent of historical promotion.
        subset = dict(active=state["active"], accepted_experiences=pool,
                      experiences={r["id"]:r for r in rows} | {i:state["experiences"][i] for i in pool})
        plan = Practice.select(subset, Practice.sync(subset),48,.0002,2)
        assert set(plan["rehearsal"]) == set(pool)
        rows.extend(subset["experiences"][i] for i in plan["rehearsal"])
    assert all(r["verified"] and r.get("split","development")=="development" for r in rows)
    random.Random(SEEDS[k]).shuffle(rows)
    return rows


def live(m, path):
    m.validate(path)
    generate = generator(m)
    return lambda prompt: generate(prompt,False)


def persist(path, orders, decide, memory=False):
    # Reconstruct from the atomic journal, including a partially completed day.
    prior = read(path) if path.exists() else []
    assert [d["order"] for d in prior] == orders[:len(prior)]
    pending = iter(a for d in prior for a in d["attempts"])
    def resume(prompt):
        a = next(pending,None)
        if a is None:
            return decide(prompt)
        assert prompt == a["messages"]
        return a["turn"]
    return run(orders,resume,memory,journal=path)


def fit(m, branch, k, arm, log):
    from lineage.smollm import torch
    path, origin = parent(k)
    if branch.manifest.exists():
        data = branch.read()
        assert data["origin"] == origin and data["arm"] == arm
        return branch.checkpoint(data["sha"])
    branch.root.mkdir(parents=True,exist_ok=True)
    data = dict(origin=origin, arm=arm, branch=f"LIFE-01/{k}/{arm}", lessons=[], costs=None)
    if arm in "CD":
        rows = lessons(k,log,arm)
        m.systems = {r["question"]:r["training_system"] for r in rows}
        torch.manual_seed(SEEDS[k])
        config = dict(steps=48,learning_rate=.0002)
        path, costs = m.train(path,rows,config,branch.root)
        data.update(lessons=rows,costs=costs,config=config)
    data["sha"] = branch.keep_checkpoint(path)
    branch.write(data)
    return branch.checkpoint(data["sha"])


def orders(k,phase):
    if phase == "dev":
        return list(schedule(SEEDS[k],1,8))
    assert phase == "test"
    rng = random.Random(SEEDS[k]+10000)
    pair = rng.sample("tape chalk glue soap wool salt rice sand".split(),2)
    days = list(schedule(SEEDS[k]+10000,1,4,pair))
    if rng.randrange(2):
        for d in days:
            d["rooms"].reverse()
    return days


def study(root,phase):
    from recovery01.study import Recovery
    m = Recovery()
    for k in SEEDS:
        days = orders(k,phase)
        if phase == "dev":
            initial = persist(root/f"{k}-initial.json",days[:4],live(m,parent(k)[0]))
            assert all(a["turn"]["seconds"] < 60 for d in initial for a in d["attempts"])
        for arm in ARMS:
            branch = Store(root/k/arm)
            if phase == "dev":
                path = fit(m,branch,k,arm,initial)
            else:
                locked = read(Path("research/LIFE-01-choices.json"))[k][arm]
                assert digest(branch.manifest) == locked["manifest"]
                path = branch.checkpoint(locked["sha"])
            decide = live(m,path)
            journal = branch.root/f"{phase}.json"
            if phase == "dev" and not journal.exists():
                save(journal,initial)
            # B recall begins only after the shared history.
            if phase == "dev" and arm == "B":
                persist(journal,days,decide,5)
            else:
                persist(journal,days,decide,arm=="B")
            probes = branch.root/"skills.json"
            if phase == "dev" and not probes.exists():
                save(probes,{name:decide([dict(role="system",content=context(k.title(),True,live=True)),
                                          dict(role="user",content=q)]) for name,q in QUESTIONS.items()})
            print(k,arm,phase,flush=True)


if __name__ == "__main__":
    root, phase = Path(sys.argv[1]),sys.argv[2]
    if phase == "verify":
        for k in SEEDS:
            for arm in ARMS:
                for split in ("dev","test"):
                    replay(read(root/k/arm/f"{split}.json"))
    else:
        study(root,phase)

