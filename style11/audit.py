from .config import *
from .data import DEV
from .sealed import TEST
import sys
root=Path(sys.argv[1]);d=read(sys.argv[2])
assert digest(SOURCE)==PARENT
for phase,rows in (("dev",DEV),("test",TEST)):
    evidence=d[phase]; labels=d[phase+"_review"]
    assert evidence["checkpoint"]==PARENT and evidence["updates"]==0 and evidence["parameters"]==134515008
    assert set(evidence["runs"])==set(labels)=={r["id"]+"-"+a for r in rows for a in ("current","guided")}
    for row in rows:
        for arm in ("current","guided"):
            key=row["id"]+"-"+arm;r=evidence["runs"][key];v=labels[key]
            q=row["question"]+("\n\nResponse guidance: "+GUIDANCE if arm=="guided" else "")
            assert r["task"]==row and r["question"]==q and q in r["assembled"] and r["generated_tokens"]<=160
            assert type(v["content"]) is bool and type(v["presentation"]) is int and 0<=v["presentation"]<=2 and v["reason"]
assert read("research/LM-N11-choices.json")["guidance"]==GUIDANCE
print("Parent, paired prompts, no updates, roster, labels and generation budgets audited")
