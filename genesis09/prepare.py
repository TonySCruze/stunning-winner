import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from genesis04.prepare import check
from .world import cases,initial,TOOLS,tools

REVIEW = Path('research/GENESIS-09-prompts.json')
SEED = 3909
PARENT = Path('runs/GENESIS-06/epoch3.pt')


def meta():
    qwen = check()['candidate']
    assert qwen == read(Path('research/GENESIS-04-choices.json'))['candidate']
    parent = digest(PARENT)
    assert parent==read(Path('research/GENESIS-06-choices.json'))['fit']['history'][2]['sha']
    review = read(REVIEW)
    assert review['tools'] == TOOLS
    for c in cases('dev'):
        row = review['families'][c['kind']+c['target']]
        assert row['schema']==tools(c)
        assert row['user'] == c['user'] and row['messages'] == initial(c,'plain')
    return dict(parent=parent,candidate=qwen,seed=SEED,review=digest(REVIEW))


if __name__ == '__main__':
    save(Path(sys.argv[1])/'meta.json',meta())
