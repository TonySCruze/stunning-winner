from .prepare import *


def choose(root):
    assert read(root/'meta.json')==locks()
    checks=read(root/'checks.json')
    assert [x['order'] for x in checks['coverage']]==[o for _,o in curriculum()]
    return dict(meta=locks(),checks=digest(root/'checks.json'))


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
