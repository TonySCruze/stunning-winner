from pathlib import Path
import sys
from autoresearch.runner import read,save
from lineage.store import Store
from life03.prepare import SEEDS


def parent(k):
    sha=read(Path('research/LIFE-03-choices.json'))[k]['hashes'][-1]
    return Store(Path('runs/LIFE-03')/k).checkpoint(sha)


if __name__=='__main__':
    save(Path(sys.argv[1])/'parents.json',{k:parent(k).name for k in SEEDS})
