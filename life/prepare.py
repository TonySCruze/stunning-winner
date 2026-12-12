import sys
from pathlib import Path
from autoresearch.runner import save, read
from recovery01.prepare import check, store
from organism_gallery.core import Gallery
from lineage.store import digest

SEEDS = {"willow":317, "alder":431}


def parent(k):
    anchor = read(Path("research/RC-01-choices.json"))[k]
    state = check(k)
    path, sha = Gallery().checkpoint(k,"rc01-recovery")
    c = state["candidates"]["rc01"]
    assert sha == anchor["after"] == c["checkpoint"] == digest(path)
    assert c["status"] == "rejected" and c["parent"] == anchor["before"]
    assert state["active"] == anchor["before"]
    return path, dict(anchor=anchor, lineage_digest=digest(store(k).manifest), seed=SEEDS[k])


if __name__ == "__main__":
    from lineage.smollm import SmolLM
    m = SmolLM()
    assert sum(p.numel() for p in m.layer.parameters()) == 3540096
    for k in SEEDS:
        path, record = parent(k)
        m.validate(path)
        save(Path(sys.argv[1])/f"{k}.json",record)
