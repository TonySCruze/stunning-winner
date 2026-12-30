from pathlib import Path
import sys
from autoresearch.runner import read
from .choose import choose
from .score import score_all

if __name__ == "__main__":
    root = Path(sys.argv[1])
    assert choose(root) == read(Path("research/GENESIS-21-choices.json"))
    assert score_all(root) == read(Path(sys.argv[2]))
