from pathlib import Path
import sys
from autoresearch.runner import read,save
from .prepare import meta

def choose(root):
    m=meta()
    assert m==read(root/"meta.json")==read(root/"dev.json")
    return m

if __name__=="__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
