import sys
from pathlib import Path
from autoresearch.runner import read
from .score import compute
from .held import TEST
from .runtime import run
from .material import lessons

root = Path(sys.argv[1])
data = read(Path(sys.argv[2]))
assert data == compute(root)
choices = read(Path("research/MC-01-choices.json"))
assert len(set(x[1] for x in TEST)) == 18
for name, raw in data.items():
    assert raw["checkpoint"] == (choices[name]["checkpoint"] if name in choices else choices["willow"]["parent"])
    for item, row in zip(TEST, raw["results"], strict=True):
        assert all(item[1] not in p for q, _, d, _ in lessons() for p in (q,d))
        assert row["on"]["turns"][0] == row["off"]["turns"][0]
        for mode in ("on","off"):
            turns = iter(row[mode]["turns"])
            def replay(prompt):
                turn = next(turns)
                assert turn["prompt"] == prompt and turn["generated_tokens"] <= 24
                return turn.copy()
            assert run(replay, item[1], mode == "on") == row[mode]
