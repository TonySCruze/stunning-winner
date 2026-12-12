import sys
from pathlib import Path
from autoresearch.runner import read,save
from .prepare import parent,SEEDS
from .prompts import cases,render

STYLES=('original','sections','brief')


def run(root,phase):
    from lineage.smollm import SmolLM
    from life.study import live
    m=SmolLM()
    for k in SEEDS:
        decide=live(m,parent(k))
        for style in STYLES:
            path=root/f'{phase}-{k}-{style}.json'
            rows=read(path) if path.exists() else []
            for i,(o,s,p) in enumerate(cases(k,phase)):
                msg=render(o,s,p,style)
                if i<len(rows):
                    assert rows[i]['messages']==msg
                    continue
                t=decide(msg)
                rows.append(dict(messages=msg,turn=t))
                save(path,rows)
            print(k,style,flush=True)


if __name__=='__main__':
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=='verify':
        from .score import score
        score(root)
    else:
        run(root,phase)
