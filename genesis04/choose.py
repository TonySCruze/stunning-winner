import sys
from pathlib import Path
from .prepare import check, digest, save, read, MODES


def choose(root):
    meta = check()
    assert meta == read(root/'meta.json')
    dev = read(root/'dev.json')
    assert dev.keys() == MODES.keys() and all(len(x['rows']) == 8 for x in dev.values())
    return dict(**meta, development=digest(root/'dev.json'))


if __name__ == '__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
