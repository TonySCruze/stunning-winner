import sys
from pathlib import Path
from autoresearch.runner import read, save, digest
from .audit import audit
if __name__ == "__main__":
    root=Path(sys.argv[1])
    path=root/"dev.json"
    audit(root,"dev",read(path))
    save(Path(sys.argv[2]),dict(development=digest(path),fixed_schedule=True))
