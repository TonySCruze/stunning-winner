import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from .audit import audit
if __name__=="__main__":
    root=Path(sys.argv[1]); audit(root,"dev",read(root/"dev.json"))
    save(Path(sys.argv[2]),dict(development=digest(root/"dev.json"),ewc=100000,si=100000,der=.1,steps=32))
