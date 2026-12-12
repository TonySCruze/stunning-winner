from .choose import FACTS,probe

def probes(i):
    rows = [probe("U"+str(j),q,a) for j,(q,a) in enumerate([
        ("What is Germany's capital city?", "Berlin"),
        ("Who wrote Hamlet?", "William Shakespeare"),
        ("What is the chemical symbol for gold?", "Au")])]
    for name in list(FACTS)[:i]:
        for j,q in enumerate([f"In which city is the {name} festival staged?",
                              f"Where can I attend the {name} festival?"]):
            rows.append(probe(name+str(j),q,FACTS[name]))
    return rows
