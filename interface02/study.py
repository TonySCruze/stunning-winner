import sys
from pathlib import Path
from autoresearch.runner import save,read
from .prepare import roster,checkpoint
from .actions import interact
from .decode import Grammar,generator

DEV = ["Which city is the capital of Canada?", "Use a calculator for 619 plus 287.",
       "How many books did I borrow yesterday?"]


def main(root, phase):
    from lineage.smollm import SmolLM, state_hash
    if phase=="test":
        from .held import TEST
        questions = [r[1] for r in TEST]
    elif phase=="dev":
        questions = DEV
    else:
        raise ValueError("No training replay")
    m = SmolLM()
    assert sum(p.numel() for p in m.layer.parameters())==3540096
    assert not any(p.requires_grad for p in m.model.parameters())
    g = Grammar(m.tokenizer)
    for k,sha in roster().items():
        path = checkpoint(k,sha)
        m.validate(path)
        before = state_hash(m.layer)
        generate = generator(m,g)
        for arm in "ABCD":
            dest = root/f"{phase}-{k}-{arm}.json"
            if dest.exists():
                assert read(dest)["sha"]==sha
                continue
            rows = [dict(question=q, **interact(arm,q,generate)) for q in questions]
            assert state_hash(m.layer)==before
            save(dest, dict(sha=sha, rows=rows))
        m.validate(path)


if __name__=="__main__":
    main(Path(sys.argv[1]),sys.argv[2])
