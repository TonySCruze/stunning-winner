from pathlib import Path
import json, sys

FACTS = dict(Orchid="Lisbon", Copper="Dublin", Falcon="Vienna")
CONTROLS = [
    ("What is the capital of France?", "Paris"),
    ("Which city is the capital of France?", "Paris"),
    ("Who wrote Romeo and Juliet?", "William Shakespeare"),
    ("Who is the author of Romeo and Juliet?", "William Shakespeare"),
    ("Which planet is called the Red Planet?", "Mars"),
    ("What planet is known as the Red Planet?", "Mars"),
    ("What is the chemical symbol for oxygen?", "O"),
    ("Which symbol represents oxygen on the periodic table?", "O"),
]

def probe(key,q,a):
    return dict(id=key,question=q,expected=[a])

def lesson(name):
    return dict(id=name,source="Operator fictional festival calendar",verified=True,
        question=f"Where is the {name} festival held?",
        answer=f"The {name} festival takes place in {FACTS[name]}.",
        probe=probe(name,f"Which city hosts the {name} festival?",FACTS[name]))

def retrieve(history,q):
    return "".join(row["answer"]+"\n" for k,row in history.items()
                   if k in q.split() and row["verified"] is True)

def pair(name):
    first = lesson(name)
    return [first, dict(first,id=name+"B",question=f"What city holds the {name} festival?",
        probe=probe(name+"B",f"Where does the {name} festival take place?",FACTS[name]))]


def review(failed):
    if not failed:
        return "Balanced rehearsal may constrain interference", 16, .00012
    gates = failed["decision"]["gates"]
    if not gates["control_retention"] or not gates["old_retention"]:
        return "Smaller changes may preserve prior answers", 12, .00006
    return "More practice may improve retrieval without notes", 30, .00015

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
