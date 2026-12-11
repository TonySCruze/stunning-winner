import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from .score import feasible,gained_earlier
if __name__=='__main__':
    root=Path(sys.argv[1]); rows=read(root/'dev.json')
    assert len(rows)==54
    save(Path(sys.argv[2]),dict(development=digest(root/'dev.json'),seed=2980,feasible=feasible(rows),gained_earlier=gained_earlier(rows,'combined'),steps=32,lr=3e-4,max_tokens=64))
