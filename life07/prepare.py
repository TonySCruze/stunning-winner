import sys
from pathlib import Path
from autoresearch.runner import save
from life06.prepare import paths as all_paths


def paths():
    return {k:p for k,p in all_paths().items() if k.endswith(('-life1','-day28'))}


if __name__=='__main__':
    save(Path(sys.argv[1])/'parents.json',{k:p.name for k,p in paths().items()})
