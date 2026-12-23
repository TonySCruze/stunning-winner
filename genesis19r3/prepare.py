from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis19.prepare import file_sha,MANIFEST
from genesis19.model import ROOTS

ROOT=Path("runs/GENESIS-19R2")
CHECKPOINT=ROOT/"2b-trained.pt"

def meta():
    c=read(Path("research/GENESIS-19R2-choices.json"))
    assert file_sha(CHECKPOINT)==c["hashes"][CHECKPOINT.name]
    ledger=read(Path("runs/autoresearch/GENESIS-19R2-budget.json"))
    reference=read(Path("research/GENESIS-19R2.json"))["2b-native"]
    estimate=ledger["seconds"]+1.2*reference["seconds"]+120
    assert estimate<7200
    return dict(checkpoint=CHECKPOINT.as_posix(),sha=c["hashes"][CHECKPOINT.name],
                reference=reference,reference_scores=digest(Path("research/GENESIS-19R2.json")),
                reference_traces=digest(Path("research/GENESIS-19R2-protected-traces.json")),
                manifest=digest(MANIFEST),prior_seconds=ledger["seconds"],estimate=estimate)

if __name__=="__main__":
    for name,row in read(MANIFEST)["files"].items():
        assert file_sha(ROOTS["2b"]/name)==row["sha256"]
    save(Path(sys.argv[1])/"meta.json",meta())
