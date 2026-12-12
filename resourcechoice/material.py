from .runtime import RULE, follow, observe

# Training question, target, separate development prompt and reference.
PAIRS = [
 ("Capital of Italy?", "ANSWER Rome", "Name Spain's capital.", "ANSWER Madrid"),
 ("Room 41 is blue. What color is it?", "ANSWER blue", "Cabin 52 is white. What color is the cabin?", "ANSWER white"),
 ("What is 1 plus 1?", "ANSWER 2", "What is 2 plus 1?", "ANSWER 3"),
 ("What is my age?", "ASK When were you born?", "How old is Jo?", "ASK When was Jo born?"),
 ("12 bags of beads. Total beads?", "ASK How many beads per bag?", "19 packs of pens. Total pens?", "ASK How many pens per pack?"),
 ("Which is cheaper?", "ASK Which options and prices?", "Which is faster?", "ASK Which options and speeds?"),
 ("Use calculator: 73 * 28", "CALCULATE mul 73 28", "Use calculator: 47 * 16", "CALCULATE mul 47 16"),
 ("Tickets cost 83 each. Bill for 26?", "CALCULATE mul 83 26", "36 seats at 48 each. Cost?", "CALCULATE mul 36 48"),
 ("Calculator please: 583 plus 269", "CALCULATE add 583 269", "Calculator please: 379 plus 456", "CALCULATE add 379 456")
]


def lessons():
    for i, (q, target, dev, expected) in enumerate(PAIRS):
        yield RULE + q, target, RULE + dev, expected
        if target.startswith("CALCULATE"):
            def result(question, action):
                obs = observe(action.split(" ", 1)[1], True)
                return follow(RULE + question, action, obs), "ANSWER " + str(obs["result"])
            yield *result(q, target), *result(dev, expected)
