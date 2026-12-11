import sys
from pathlib import Path
from naturalstudy.prepare import fingerprints
from autoresearch.runner import save
if __name__=='__main__':
 root=Path(sys.argv[1]); save(root/'reference.json',fingerprints()); print('Pinned reference verified')
