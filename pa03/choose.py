from .prepare import *


def choose(root):
    validate()
    assert meta()==read(root/'meta.json')
    out={}
    for k in SEEDS:
        data=read(root/f'{k}.json')
        assert len(data['actions'])==sum(len(ep['rows']) for p in sorted((ROOT/k).glob('day*.json')) for ep in read(p)['jobs'])+sum(len(ep['rows']) for p in sorted((ROOT/k).glob('practice*.json')) for ep in read(p)['attempts'])
        out[k]=digest(root/f'{k}.json')
    return dict(checkpoints=meta(),inventory=out,arms=list(ARMS),rendered=digest(root/'rendered.json'))


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
