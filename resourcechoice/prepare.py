import sys
from pathlib import Path
from autoresearch.runner import save, read
from lineage.store import Store
from .runtime import RULE

SEEDS = dict(willow=17, alder=43)
PARENT = "5d0c7d5a4da02f3fdc6e97f0fd362a39e1c8c11c62f611b293ce2f963c9931ca"


if __name__ == "__main__":
    root = Path(sys.argv[1])
    path = root / "benchmark.json"
    if not path.exists():
        from lineage.smollm import SmolLM
        model = SmolLM()
        assert sum(p.numel() for p in model.layer.parameters()) == 3540096
        for key in SEEDS:
            store = Store(Path("organisms") / key)
            assert store.read()["active"] == PARENT and not store.read()["experiences"]
            model.validate(store.checkpoint(PARENT))
        save(path, model.respond(store.checkpoint(PARENT), [
            dict(role="user", content=RULE + "What is 5 times 7?")], 24))
    print(read(path))
    if read(path)["seconds"] > 15:
        raise TimeoutError("Pilot exceeds inference budget")
