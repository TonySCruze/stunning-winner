from .common import *
from .data import DEV,training
from .sealed import TEST
from lineage.store import Store
import sys
root=Path(sys.argv[1]);d=read(sys.argv[2]);lock=read("research/LM-N12-choices.json")
assert digest(SOURCE)==PARENT and d["choices"]==lock
assert not ({r["question"] for r in training()} & {prompted(r["question"]) for r in DEV+TEST})
assert len({r["question"] for r in DEV+TEST})==20
for key,value in d.items():
    if key not in ("choices","reviewer"):assert value==read(root/(key.replace("_","-")+".json"))
for item in lock["roster"]:
    r=d[item["name"].replace("-","_")];i=int(item["name"][-1]);assert r["parent"]==PARENT and r["config"]==CONFIGS[i]
    assert digest(Store(root).checkpoint(r["checkpoint"]))==r["checkpoint"]
    cost=r["cost"];assert cost["parameters"]==134515008 and cost["trainable"]==3540096
    assert [h["experience"] for h in cost["history"]]==[training()[s%len(training())]["id"] for s in range(CONFIGS[i]["steps"])]
    assert verdict(d["parent_dev_review"],d[item["name"].replace("-","_")+"_review"],list(d["parent_dev_review"]))==item["decision"]
for rows,res in ((DEV,d["parent_dev"]),(TEST,d["parent_test"]),(TEST,d["candidate_test"]))+tuple((DEV,d[r["name"].replace("-","_")]["responses"]) for r in lock["roster"]):
    assert set(res)=={r["id"] for r in rows}
    for row in rows:
        r=res[row["id"]];assert r["task"]==row and r["question"]==prompted(row["question"]) and r["question"] in r["assembled"] and r["generated_tokens"]<=160
print("Parent, candidate hashes, training roster, held-out prompts and evidence audited")
