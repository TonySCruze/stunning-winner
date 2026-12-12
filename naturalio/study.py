from pathlib import Path
import sys
from autoresearch.runner import read,save
from .development import FAMILIES
from .prepare import roster,checkpoint
from .runtime import generator,interact


def run(root,phase):
    from lineage.smollm import SmolLM,state_hash
    if phase=="test":
        from .held import QUESTIONS as cases
    elif phase=="dev":
        cases={k:FAMILIES[k] for k in ("instruction","tool","direct")}
    else:
        raise ValueError("No fit to replay")
    m=SmolLM()
    assert not any(p.requires_grad for p in m.model.parameters())
    generate=generator(m)
    for k,sha in roster().items():
        p=root/f"{phase}-{k}.json"
        if k=="stock":
            m.layer.load_state_dict(m.original)
        else:
            m.validate(checkpoint(k,sha))
        if not p.exists():
            before=state_hash(m.layer)
            rows={key:interact(generate,q,"Evo",True,key=="tool") for key,q in cases.items()}
            rows["optional"]=interact(generate,cases["tool"],"Evo")
            assert state_hash(m.layer)==before
            save(p,dict(sha=sha,rows=rows))
        assert read(p)["sha"]==sha
        print(k,"complete",flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]),sys.argv[2])
