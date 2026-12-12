import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from life11.prepare import paths
from .world import lessons

if __name__=='__main__':
    root=Path(sys.argv[1])
    save(root/'parents.json',{k:p.name for k,p in paths().items()})
    save(root/'lessons.json',list(lessons()))
