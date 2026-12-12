from .study import *

line = Lineage(Path(sys.argv[1]), Organism(Path(sys.argv[1])))
if not line.store.manifest.exists():
    path = line.store.root/"base.pt"
    line.backend.export(path)
    line.create(path, [probe(str(i), q, a) for i,(q,a) in enumerate(CONTROLS[:4]+CONTROLS[6:])])
else:
    line.recover()

