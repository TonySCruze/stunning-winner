from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from .prepare import meta
from .world import jobs
from .engine import scores


def choose(root):
    info=meta()
    assert info==read(root/"meta.json")
    raw=read(root/"dev-evidence.json")
    measured=scores(list(jobs("dev")),raw)
    assert measured==raw["scores"]
    return dict(**info,development=measured,evidence=digest(root/"dev-evidence.json"),
                decision="No training or checkpoint selection. Lock the unchanged GENESIS-15 baseline.")


if __name__=="__main__":
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
