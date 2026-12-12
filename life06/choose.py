import sys
from pathlib import Path
from autoresearch.runner import read,save,digest
from .prepare import roster
from .tasks import cases,judge,FAMILIES


def measure(root,key,split,parent):
    file=root/f'{split}-{key}.json'
    data=read(file)
    tasks=list(cases(split))
    assert data['parent']==parent and len(tasks)==len(data['turns'])
    scores={}
    for name in FAMILIES:
        rows=[judge(c,t) for c,t in zip(tasks,data['turns']) if c['family']==name]
        scores[name]=dict(done=sum(r['correct'] for r in rows),
                          pairs=sum(a['correct'] and b['correct'] for a,b in zip(rows[::2],rows[1::2])),
                          east=sum(r['room']=='east' for r in rows),west=sum(r['room']=='west' for r in rows),
                          items=sum(r['item'] is True for r in rows))
    return dict(**data,scores=scores,digest=digest(file))


def choose(root):
    parents=roster()
    assert parents==read(root/'parents.json')
    out={}
    for k,p in parents.items():
        d=measure(root,k,'dev',p)
        out[k]={name:d[name] for name in ('layer','fixed','signature','scores','digest','parent')}
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
