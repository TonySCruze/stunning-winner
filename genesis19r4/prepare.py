from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from genesis19.prepare import file_sha,MANIFEST
from genesis19.model import ROOTS
from genesis19r3.prepare import CHECKPOINT

def meta():
    c=read(Path("research/GENESIS-19R2-choices.json"))
    assert file_sha(CHECKPOINT)==c["hashes"][CHECKPOINT.name]
    raw=read(Path("research/GENESIS-19R2-protected-traces.json"))["2b-native"]["probes"]
    indices=[i for i,p in enumerate(raw) if p["world"]=="review"]
    assert len(indices)==8
    ledger=read(Path("runs/autoresearch/GENESIS-19R3-budget.json"))
    assert ledger["seconds"]==7200
    return dict(checkpoint=CHECKPOINT.as_posix(),sha=file_sha(CHECKPOINT),indices=indices,
                reference_correct=sum(raw[i]["outcome"]=="correct" for i in indices),
                reference_traces=digest(Path("research/GENESIS-19R2-protected-traces.json")),
                prior_seconds=ledger["seconds"],cap_seconds=8100)

if __name__=="__main__":
    for name,row in read(MANIFEST)["files"].items():
        assert file_sha(ROOTS["2b"]/name)==row["sha256"]
    save(Path(sys.argv[1])/"meta.json",meta())
