import sys
from pathlib import Path
from autoresearch.runner import digest, save, read
if __name__=='__main__':
    root=Path(sys.argv[1])
    assert len(read(root/'dev.json'))==54
    save(Path(sys.argv[2]),dict(development=digest(root/'dev.json'),seed=1980))
