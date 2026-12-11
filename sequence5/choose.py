import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from .score import feasible
from .audit import audit_phase
if __name__=='__main__':
 root=Path(sys.argv[1]); rows=read(root/'dev.json'); audit_phase(root,'dev',rows)
 save(Path(sys.argv[2]),dict(development=digest(root/'dev.json'),feasible=feasible(rows),steps=32,lr=.0003,lessons=4,test_worlds=3,max_tokens=64))
