import sys
from pathlib import Path
from autoresearch.runner import save
from naturalstudy.prepare import fingerprints

if __name__ == "__main__":
    save(Path(sys.argv[1]) / "reference.json", fingerprints())
