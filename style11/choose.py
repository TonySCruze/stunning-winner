from .config import *
import sys
root=Path(sys.argv[1]); d=read(root/"dev.json"); labels=read(root/"dev-review.json")
assert d["checkpoint"]==PARENT and len(labels)==4
save(sys.argv[2],dict(checkpoint=PARENT,guidance=GUIDANCE,selection="One prospective instruction; no sweep or weight changes"))
