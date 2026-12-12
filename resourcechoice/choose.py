import sys
from pathlib import Path
from autoresearch.runner import save
from lineage.store import Store, digest
from .prepare import SEEDS, PARENT


def choices():
    result = {}
    for key, seed in SEEDS.items():
        store = Store(Path("organisms") / key)
        state = store.read()
        c = state["candidates"]["mc01"]
        sha = c["checkpoint"]
        if c["parent"] != PARENT or digest(store.checkpoint(sha)) != sha:
            raise ValueError("Unexpected ancestry")
        result[key] = dict(seed=seed, identity=state["individual"], lineage=state["id"],
                           checkpoint=sha, parent=PARENT, status=c["status"],
                           decision=c["decision"], costs=c["costs"])
    return result


if __name__ == "__main__":
    save(Path(sys.argv[2]), choices())
