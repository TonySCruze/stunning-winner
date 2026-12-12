from .choose import FACTS, probe


def probes(i):
    rows = [probe(name+str(j), q, [FACTS[name]]) for name in list(FACTS)[:i]
            for j,q in enumerate((f"Where is the {name} collection stored?",
                                  f"Which location houses the {name} collection?"))]
    return rows+[probe("U0","What is the opposite of wet?",["dry"]),
                 probe("U1","What is two plus six?",["8","eight"]),
                 probe("U2","What color is a ripe banana?",["yellow"])]
