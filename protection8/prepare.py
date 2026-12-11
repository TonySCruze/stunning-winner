import sys
from pathlib import Path
from naturalstudy.prepare import fingerprints
from autoresearch.runner import save, digest
if __name__=="__main__":
    root=Path(sys.argv[1])
    parents={str(p):digest(p) for phase,n in (("dev",1),("test",3)) for w in range(n)
             for p in [Path(f"runs/LM-N05/{phase}-w{w}-combined-4.pt")]}
    save(root/"reference.json",dict(reference=fingerprints(),parents=parents))
