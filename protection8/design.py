import re
from sequence5.data import cases as parent_cases

ARMS = ("ordinary", "replay", "ewc", "ewc_replay", "der", "si", "combined")
WORLDS = {"dev": (0,), "test": (0, 1, 2)}
NEW = {
    "dev": (("Solace","helmet"),("Trellis","scarf")),
    "test": (("Valley","gloves"),("Winter","boots")),
}
def cases(phase, world):
    old, controls = parent_cases(phase, world)
    new = [dict(teach=f"What equipment does the {n} club require?",
                reply=f"The {n} club requires {v}.",
                question=f"What should I bring for the {n} club?",
                target=v) for n,v in NEW[phase]]
    return old, new, controls

def credit(text, target, alternatives, instruction=False):
    words = re.findall(r"[a-z0-9]+",text.lower())
    if instruction:
        return words == [target]
    aliases = {target.lower()}
    if target == "seven":
        aliases.add("7")
    for sentence in re.split(r"[.!?
]+",text.lower()):
        tokens=set(re.findall(r"[a-z0-9]+",sentence))
        if tokens & aliases:
            rivals={v.lower() for v in alternatives} - {target.lower()}
            return not tokens & (rivals | {"not","never","maybe","possibly"})
    return False
