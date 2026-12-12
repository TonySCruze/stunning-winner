"""Serve archived traces and run isolated single-day copies."""
from pathlib import Path
from autoresearch.runner import read
from lineage.store import Store
from .study import live, persist
from .world import schedule, replay


def journal(app, data):
    key, arm, split = data["id"], data["arm"], data["split"]
    if key not in ("willow","alder") or arm not in ("A","B","C","D"):
        raise ValueError("Unknown branch")
    record = read(Path("research/LIFE-01.json"))[key][arm]
    sha = record["lineage"]["sha"]
    if split in ("dev","test"):
        if data.get("step"):
            raise ValueError("Archive is read-only")
        days = replay(record[split])
    elif split == "live":
        sandbox = Store(Path("runs/gallery-lives")/key/arm/sha)
        with app.lock, sandbox.writer():
            path = sandbox.root/"days.json"
            days = read(path) if path.exists() else []
            if data.get("step") is True:
                complete = not days or days[-1]["done"] or len(days[-1]["attempts"]) == 2
                count = len(days) + int(complete)
                if count > 10000:
                    raise ValueError("Session limit")
                checkpoint = Store(Path("runs/LIFE-01")/key/arm).checkpoint(sha)
                if app.backend is None:
                    from lineage.smollm import SmolLM
                    app.backend = SmolLM()
                days = persist(path,list(schedule(19,1,count)),live(app.backend,checkpoint),arm=="B")
    else:
        raise ValueError("Unknown journal")
    return dict(sha=sha,lessons=len(record["lineage"]["lessons"]),days=days)
