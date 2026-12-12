import sys
from pathlib import Path
from autoresearch.runner import read
from .score import score
from .world import Send

if __name__ == "__main__":
    root = Path(sys.argv[1])
    evidence = read(Path(sys.argv[2]))
    assert score(root) == evidence
    for arms in evidence.values():
        for arm,row in arms.items():
            assert {d["order"]["item"] for d in row["test"]}.isdisjoint({"paper","ink"})
            for day in row["test"] + row["dev"]:
                order = day["order"]
                target = Send(order["item"],dict(zip(["red","blue"],order["rooms"]))[order["team"]])
                for a in day["attempts"]:
                    turn = a["turn"]
                    assert not turn["masks"] and not turn["prefix"]
                    assert len(turn["ids"]) == turn["generated_tokens"] <= 192
                    hit = not turn["capped"] and Send.parse(turn["text"]) == target
                    assert hit == (a["result"]=="Delivered.")
                assert day["done"] == hit
