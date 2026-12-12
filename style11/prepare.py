from .config import *
import sys
from autoresearch.budget import require_managed_run
require_managed_run()
assert digest(SOURCE) == PARENT
root=Path(sys.argv[1]); root.mkdir(parents=True,exist_ok=True)
save(root/"parent.json",dict(checkpoint=PARENT,source=str(SOURCE),parameters=134515008,updates=0))
