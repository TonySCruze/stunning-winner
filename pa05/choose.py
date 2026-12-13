from .prepare import *


def choose(root):
    assert locks()==read(root/'meta.json')
    assert len(read(root/'checks.json'))==48
    return dict(meta=locks(),checks=digest(root/'checks.json'))


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
