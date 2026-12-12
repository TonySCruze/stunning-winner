from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from .prepare import roster

files={}
for key,sha in roster().items():
    p=Path(sys.argv[1])/f"dev-{key}.json"
    d=read(p)
    assert d["sha"]==sha and d["seconds"]<30 and len(d["rows"])==15
    assert all(c["same_top"] and c["max_delta"]<.01 for c in d["batch_checks"])
    files[p.name]=digest(p)
save(Path(sys.argv[2]),dict(roster=roster(),dev=files))
