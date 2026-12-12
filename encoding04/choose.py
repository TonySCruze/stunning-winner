import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from .prepare import roster
from .design import ARMS,DEV,conditions

root=Path(sys.argv[1])
files={}
for k,sha in roster().items():
    p=root/f"dev-{k}.json"
    d=read(p)
    assert d["sha"]==sha and d["seconds"]<30
    assert len(d["rows"])==len(list(conditions(DEV))) and d["prompts"]==50
    for row in d["rows"]:
        assert abs(sum(row["probabilities"])-1)<1e-9 and 0<row["mass"]<=1
    files[p.name]=digest(p)
save(Path(sys.argv[2]),dict(roster=roster(),arms=list(ARMS),development=files))
