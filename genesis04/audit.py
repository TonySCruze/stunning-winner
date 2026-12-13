from .score import score,read,sys,Path
from .choose import choose

if __name__=='__main__':
    root = Path(sys.argv[1])
    assert choose(root) == read(Path('research/GENESIS-04-choices.json'))
    assert score(root) == read(Path(sys.argv[2]))
