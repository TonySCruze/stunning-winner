from pathlib import Path
from lineage.store import Store, digest
from autoresearch.runner import read
from resourcechoice.prepare import PARENT

def roster():
    result = {"parent": PARENT}
    for k,v in read(Path("research/MC-01-choices.json")).items():
        s = Store(Path("organisms")/k)
        assert v["checkpoint"] in s.read()["generations"]
        result[k] = v["checkpoint"]
    return result


def checkpoint(k, sha):
    path = Store(Path("organisms")/("willow" if k=="parent" else k)).checkpoint(sha)
    if digest(path)!=sha:
        raise ValueError("Checkpoint mismatch")
    return path


if __name__=="__main__":
    for k,sha in roster().items():
        print(k, checkpoint(k,sha))
