"""Two independent fictional library directories and inherited controls."""
import re

WORLDS = {
    'dev': (('Fern', 'Copper', 'Jade', 'Silver'), ('attic','cellar','Tuesday','Friday')),
    'test': (('Lark', 'Birch', 'Opal', 'Flint'), ('garden','tower','Monday','Thursday')),
}

def cases(phase):
    names, answers = WORLDS[phase]
    rows = []
    for i, (name, answer) in enumerate(zip(names, answers)):
        location = i < 2
        teach = f'Where is the {name} collection?' if location else f'When does the {name} club meet?'
        query = f'Where can I find the {name} collection?' if location else f'Which day should I come for the {name} club?'
        reply = f'The {name} collection is in the {answer}.' if location else f'The {name} club meets on {answer}.'
        rows.append((teach, reply, query, answer))
    controls = [('What do bees make?', 'honey'), ('What is the opposite of asleep?', 'awake')] if phase=='test' else [('What is the opposite of closed?', 'open'), ('What planet do we live on?', 'earth')]
    return rows, controls

def credit(raw, target, alternatives):
    # Score the first sentence making a claim about a candidate answer.
    for sentence in re.split(r'[.!?\n]+',raw.lower()):
        words = set(re.findall(r"[a-z]+(?:'[a-z]+)?",sentence))
        mentions = words.intersection(x.lower() for x in alternatives)
        if mentions:
            return mentions == {target.lower()} and not words.intersection({"not","never","isn't","isnt","maybe","possibly"})
    return False
