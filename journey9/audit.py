from .choose import *
from .sealed import probes
from lineage.engine import decision, Policy
from lineage.scoring import score

root = Path(sys.argv[1])
d = json.loads(Path(sys.argv[2]).read_text())
s = d["state"]
lock = choices(root)
assert lock == json.loads(Path("research/LM-N09-choices.json").read_text())
assert len(d["runs"]) == 12 and len(s["candidates"]) <= 6
history = {}
for i,name in enumerate(FACTS,1):
    row = s["experiences"][name]
    assert lesson(name).items() <= row.items() and row["parent"] == lock["chain"][i-1]
    history[name] = row
    for aid in range(2):
        for arm,index in (("line",i),("base",0)):
            r = d["runs"][f"{i}-{arm}-{aid}"]
            assert r["checkpoint"] == lock["chain"][index]
            expected = probes(i)
            for p in expected:
                p["context"] = retrieve(history,p["question"]) if aid else ""
                p["question"] = p["context"]+p["question"]
                out = r["responses"][p["id"]]
                assert score(out["text"],p)["correct"] is out["correct"] is not None
            assert expected == r["prompts"] and len(expected)==len(r["responses"])
for key,c in s["candidates"].items():
    cost = c["costs"]
    assert (cost["parameters"],cost["trainable"]) == (134515008,3540096)
    _, steps, rate = review(s["candidates"][key[:-1]+"0"] if key.endswith("1") else None)
    assert c["request"]["training"] == dict(steps=steps, learning_rate=rate)
    roster = [key[:-1]]+s["reviews"][key]["replay"]
    assert [r["experience"] for r in cost["history"]] == [roster[j%len(roster)] for j in range(steps)]
    result = decision(c["parent_evaluation"],c["evaluation"],c["probes"],Policy())
    assert result == c["decision"] and result["accepted"] == (c["status"]=="accepted")
