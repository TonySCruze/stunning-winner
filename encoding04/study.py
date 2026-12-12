from pathlib import Path
import sys
from autoresearch.runner import read,save
from .prepare import roster,checkpoint
from .design import DEV
from .probe import measure


def run(root,phase):
    from lineage.smollm import SmolLM,state_hash
    if phase=="dev":
        cases=DEV
    elif phase=="test":
        from .held import TEST
        cases=TEST
    else:
        raise ValueError("No fits to replay")
    m=SmolLM()
    assert not any(p.requires_grad for p in m.model.parameters())
    assert sum(p.numel() for p in m.layer.parameters())==3540096
    for k,sha in roster().items():
        path=checkpoint(k,sha)
        dest=root/f"{phase}-{k}.json"
        if not dest.exists():
            m.validate(path)
            before=state_hash(m.layer)
            d=measure(m,cases)
            assert state_hash(m.layer)==before
            save(dest,dict(sha=sha,**d))
        assert read(dest)["sha"]==sha
        print(k,"complete",flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]),sys.argv[2])
