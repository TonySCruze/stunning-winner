from pathlib import Path
import sys
import pydantic
from autoresearch.runner import save,read,digest
from .prepare import roster
from .study import DEV

root = Path(sys.argv[1])
files = {}
for k,sha in roster().items():
    for a in "ABCD":
        p = root/f"dev-{k}-{a}.json"
        d = read(p)
        assert d["sha"]==sha and [x["question"] for x in d["rows"]]==DEV
        assert all(t["seconds"]<15 for r in d["rows"] for t in r["turns"])
        files[p.name]=digest(p)
save(Path(sys.argv[2]),dict(roster=roster(),arms="ABCD",development=files,pydantic=pydantic.__version__))
