from pathlib import Path
import sys
from autoresearch.runner import read
from life.world import Send
from .score import score


def audit(data):
    for row in data.values():
        for split in ("dev","test"):
            for arm,log in row[split]["logs"].items():
                cells = set()
                for day in log:
                    o = day["order"]
                    target = Send(o["item"],o["roster"][o["team"]])
                    cells.add((o["item"],o["team"],target.room,next(iter(o["roster"]))))
                    for a in day["attempts"]:
                        t = a["turn"]
                        assert len(t["ids"])==t["generated_tokens"]<=192 and not t["prefix"] and not t["masks"]
                        assert a["done"]==(not t["capped"] and Send.parse(t["text"])==target)
                        assert ("Unsuccessful." in a["event"])==(arm in "BC" and not a["done"])
                if split=="test":
                    assert len(cells)==len(log)==16
                    assert all(c[0] not in ("paper","ink","tape","chalk") and c[1] not in ("red","blue") for c in cells)


if __name__=="__main__":
    evidence = read(Path(sys.argv[2]))
    assert evidence==score(Path(sys.argv[1]))
    audit(evidence)
