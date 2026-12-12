from .choose import *
from .sealed import probes
from .meaning import judge
from lineage.engine import decision, Policy

def check(p,r):
    label = None if r["capped"] else judge(r["text"],p)
    assert p["question"] in r["assembled"] and r["generated_tokens"]<=128
    if label is None:
        assert r["reviewer"]=="Codex" and r["reason"] and r["initial"] is None
    else:
        assert label is r["correct"]
    assert type(r["correct"]) is bool

root = Path(sys.argv[1])
d = json.loads(Path(sys.argv[2]).read_text())
s = d["state"]
lock = choices(root)
assert lock == json.loads(Path("research/LM-N10-choices.json").read_text())
assert len(d["runs"]) == 12 and len(s["candidates"]) <= 6
history = {}
for i,name in enumerate(FACTS,1):
    for item in pair(name):
        row = s["experiences"][item["id"]]
        assert item.items() <= row.items() and row["parent"] == lock["chain"][i-1]
        check(dict(item["probe"],question=item["question"]),row["attempt"])
    history[name] = s["experiences"][name]
    for aid in range(2):
        for arm,index in (("line",i),("base",0)):
            r = d["runs"][f"{i}-{arm}-{aid}"]
            assert r["checkpoint"] == lock["chain"][index]
            expected = probes(i)
            for p in expected:
                p["context"] = retrieve(history,p["question"]) if aid else ""
                p["question"] = p["context"]+p["question"]
                check(p,r["responses"][p["id"]])
            assert expected == r["prompts"] and len(expected)==len(r["responses"])
for key,c in s["candidates"].items():
    cost = c["costs"]
    assert (cost["parameters"],cost["trainable"]) == (134515008,3540096)
    _, steps, rate = review(s["candidates"][key[:-1]+"0"] if key.endswith("1") else None)
    assert c["request"]["training"] == dict(steps=steps, learning_rate=rate)
    roster = [key[:-1],key[:-1]+"B"]+s["reviews"][key]["replay"]
    assert [r["experience"] for r in cost["history"]] == [roster[j%len(roster)] for j in range(steps)]
    for p in c["probes"]:
        for field in ("parent_evaluation","evaluation"):
            check(p,c[field][p["id"]])
    assert c["decision"]==decision(c["parent_evaluation"],c["evaluation"],c["probes"],Policy(2,0,0))
    assert c["decision"]["accepted"] == (c["status"]=="accepted")
