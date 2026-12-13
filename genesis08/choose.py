from .prepare import Path,sys,read,save,digest,meta
from .score import assess


def choose(root):
    info = meta()
    assert info==read(root/'meta.json')
    dev = root/'dev.json'
    fit = read(root/'fit.json')
    assert len(fit['history'])==3
    for i,e in enumerate(fit['history'],1):
        assert len(e['losses'])==12 and digest(root/f'epoch{i}.pt')==e['sha']
    assert len(read(root/'probabilities.json'))==4
    return dict(**info,probabilities=digest(root/'probabilities.json'),fit=fit,lessons=digest(root/'lessons.json'),development=digest(dev),results=assess(read(dev),'dev'))


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
