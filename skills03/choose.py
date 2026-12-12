from pathlib import Path
import sys
from autoresearch.runner import save,read,digest
from . import dev
from .prepare import roster
from .score import collect,material
from .tasks import SKILLS

root=Path(sys.argv[1])
files={}
for k,sha in roster().items():
    for skill in (*SKILLS,"combined"):
        p=root/f"dev-{k}-{skill}.json"
        d=read(p)
        assert d["sha"]==sha
        assert all(t["seconds"]<15 for row in d["rows"] for t in row["turns"])
        collect(d["rows"],material(dev,skill))
        files[p.name]=digest(p)
save(Path(sys.argv[2]),dict(roster=roster(),skills=list(SKILLS),development=files))
