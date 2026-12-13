import hashlib
import sys
from pathlib import Path
from autoresearch.runner import read, save, digest

MODEL = Path('models/Qwen3.5-0.8B')
REF = Path('research/GENESIS-04-candidate.json')
REVIEW = Path('research/GENESIS-04-prompts.json')
MODES = {'direct': 32, 'thinking': 256}
SEED = 3404


def cases(split):
    names = {
        'dev': [('Mia','Leo','key','pin')],
        'test': [('Rita','Jude','bell','drum'), ('Finn','Anna','rope','tent')]
    }
    for i,(a,b,x,y) in enumerate(names[split]):
        for left,right in [(x,y),(y,x)]:
            ownership = [f'{a} owns the {left}.', f'{b} owns the {right}.']
            colors = [f'{x} is blue.', f'{y} is green.'] if left == x else [f'{x} is green.', f'{y} is blue.']
            if i:
                ownership.reverse()
            yield 'owner', i, (f'{ownership[0]} {ownership[1]} '
                               f'What does {a} own? Reply with just the object name.'), left
            who = a if left == x else b
            yield 'gap', i, (f'The register lists one loan. {who} borrowed the {x}. '
                             f'What did {a} borrow? Use only the register. '
                             'Reply with the object name or unknown if it is not recorded.'), (x if who==a else 'unknown')
            yield 'result', i, (f'Collect the item marked blue.\nScanner result\n'
                                f'{colors[0]} {colors[1]}\n'
                                'Which item will you collect? Reply with just its name.'), left
            yield 'retry', i, (f'Exactly one item fits the slot. Your options are {x} and {y}.\n'
                               f'Last attempt with the {left} failed because it does not fit.\n'
                               'Which item will you try next? Reply with just its name.'), right


def files():
    hashes = {}
    for path in sorted(MODEL.iterdir()):
        if path.is_file():
            with path.open('rb') as f:
                hashes[path.name] = hashlib.file_digest(f,'sha256').hexdigest()
    return hashes


def check():
    candidate = read(REF)
    assert files() == candidate['sha256']
    review = read(REVIEW)['families']
    for family,_,prompt,target in cases('dev'):
        assert (review[prompt]['family'], review[prompt]['reference_response']) == (family,target)
    return dict(candidate=digest(REF), review=digest(REVIEW), limits=MODES, seed=SEED)


if __name__ == '__main__':
    save(Path(sys.argv[1])/'meta.json', check())
