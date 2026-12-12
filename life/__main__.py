"""Read-only research observer and separate one-day-at-a-time sandbox."""
import argparse
from pathlib import Path
from autoresearch.runner import read, save
from organism_gallery.core import Gallery,safe_id
from lineage.store import Store
from .study import live,persist
from .world import schedule,replay


def display(log):
    for d in replay(log):
        print("Day",d["order"]["day"]," | ",d["attempts"][0]["observation"])
        for a in d["attempts"]:
            if a["memory"]:
                print("Runtime recall",a["memory"])
            print("Model",a["turn"]["text"],"\nTerminal",a["result"],a["stock"])
    print("Delivered",sum(d["done"] for d in log),"of",len(log))


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("individual")
    p.add_argument("--snapshot",default="rc01-recovery")
    p.add_argument("--view",choices=list("ABCD"))
    p.add_argument("--split",choices=["dev","test"],default="dev")
    p.add_argument("--session",default="home")
    args = p.parse_args()
    k = safe_id(args.individual)
    if args.view:
        row = read(Path("research/LIFE-01.json"))[k][args.view]
        print(row["lineage"]["sha"],"Teacher examples",len(row["lineage"]["lessons"]))
        display(row[args.split])
    else:
        from lineage.smollm import SmolLM
        path,sha = Gallery().checkpoint(k,args.snapshot)
        folder = Path("runs/lives")/k/sha/safe_id(args.session)
        with Store(folder).writer():
            file = folder/"days.json"
            days = read(file) if file.exists() else []
            complete = not days or days[-1]["done"] or len(days[-1]["attempts"])==2
            n = len(days)+int(complete)
            if n > 10000:
                raise ValueError("Session limit")
            display(persist(file,list(schedule(19,1,n)),live(SmolLM(),path)))
