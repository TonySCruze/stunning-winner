"""Development-only feedback and frozen policy."""
from pathlib import Path
import json
import sys

FACTS = dict(Kestrel="attic", Marigold="cellar", Nimbus="garden")
CONTROLS = [("What is the opposite of hot?", ["cold"]),
            ("What is three plus four?", ["seven", "7"]),
            ("What color is grass usually?", ["green"])]


def probe(key, question, answers):
    return dict(id=key, question=question+" Answer in one word.", expected=answers)


def lesson(name):
    return dict(id=name, source="Operator synthetic collection register v1", verified=True,
                question=f"Where is the {name} collection? Answer in one word.",
                answer=FACTS[name],
                probe=probe(name, f"Where can I find the {name} collection?", [FACTS[name]]))


def retrieve(history, question):
    return "".join(f"{key} collection: {row['answer']}.\n"
                   for key, row in history.items()
                   if key in question.split() and row.get("verified") is True)


def review(failed):
    if not failed:
        return "Practice the verified correction with earlier examples", 24, .0003
    gates = failed["decision"]["gates"]
    if not gates["control_retention"] or not gates["old_retention"]:
        return "Possible interference, halve the learning rate", 24, .00015
    return "Possible underpractice, extend rehearsal", 40, .0003


def choices(root):
    from lineage.store import Store, digest
    store = Store(root)
    s = store.read()
    parent = s["generations"][0]
    chain = [parent]
    for key in FACTS:
        for j in range(2):
            c = s["candidates"][key+str(j)]
            assert c["parent"] == parent and c["status"] in ("accepted", "rejected")
            store.checkpoint(c["checkpoint"])
            if c["status"] == "accepted":
                parent = c["checkpoint"]
                break
        chain.append(parent)
    assert parent == s["active"]
    return dict(chain=chain, manifest=digest(store.manifest))


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(json.dumps(choices(Path(sys.argv[1])), indent=2))
