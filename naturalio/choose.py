import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from .prepare import roster,reviewed

reviewed()
files={}
for k,sha in roster().items():
    path=Path(sys.argv[1])/f"dev-{k}.json"
    d=read(path)
    assert d["sha"]==sha and len(d["rows"])==4
    assert all(t["seconds"]<45 for row in d["rows"].values() for t in row["turns"])
    files[path.name]=digest(path)
save(Path(sys.argv[2]),dict(roster=roster(),files=files))
