from .study import *

line = Lineage(Path(sys.argv[1]), Organism())
if not line.store.manifest.exists():
    path = line.store.root/"base.pt"
    line.backend.export(path)
    line.create(path, [probe(str(i), q, a) for i,(q,a) in enumerate(CONTROLS)])
else:
    line.recover()
