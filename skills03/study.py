import sys
from pathlib import Path
from autoresearch.runner import read,save
from interface02.decode import generator
from .tasks import trial,SKILLS,SkillGrammar
from .prepare import checkpoint,roster
from .score import material,collect


def run(root,phase):
    if phase=="dev":
        from . import dev as cases
    elif phase=="test":
        from . import held as cases
    else:
        raise ValueError("Inference only")
    from lineage.smollm import SmolLM, state_hash
    m=SmolLM()
    assert sum(p.numel() for p in m.layer.parameters())==3540096
    assert not any(p.requires_grad for p in m.model.parameters())
    generate=generator(m,SkillGrammar(m.tokenizer))
    isolated={}
    for group in (SKILLS,("combined",)):
        for key,sha in roster().items():
            path=checkpoint(key,sha)
            m.validate(path)
            before=state_hash(m.layer)
            for skill in group:
                dest=root/f"{phase}-{key}-{skill}.json"
                items=material(cases,skill)
                if not dest.exists():
                    rows = [trial(generate,item[0],skill,item[1] if skill in
                             ("arguments","hidden","observation") else "") for item in items]
                    assert before==state_hash(m.layer)
                    save(dest,dict(sha=sha,rows=rows))
                record=read(dest)
                assert record["sha"]==sha
                if skill!="combined":
                    isolated[key+"-"+skill]=collect(record["rows"],items)
                print(key,skill,"done",flush=True)
        if group==SKILLS:
            assert len(isolated)==len(roster())*len(SKILLS)
            save(root/f"{phase}-isolated.json",isolated)


if __name__=="__main__":
    run(Path(sys.argv[1]),sys.argv[2])
