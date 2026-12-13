from .prepare import *
from collections import defaultdict


def analyze(rows,split):
    pairs=defaultdict(list)
    answers=extra=0
    for x,c in zip(rows,cases(split),strict=True):
        assert x['case']==c
        lines=x['output'].strip().splitlines()
        first=lines[0].strip().lower().removesuffix('.') if lines else ''
        ok=first==c['answer'] and not (x['limit'] and len(lines)==1)
        pairs[c['pair']].append(ok)
        answers+=int(ok)
        extra+=int(len(lines)>1)
    skills=defaultdict(int)
    for pair,marks in pairs.items():
        assert len(marks)==2
        skills[pair.split('-')[1]]+=int(all(marks))
    return dict(pairs=sum(skills.values()),answers=answers,extra=extra,skills=dict(skills))


def choose(root):
    check_review()
    pins=read(root/'files.json')
    summaries={}
    for arm,(name,fmt) in ARMS.items():
        path=root/f'dev-{arm}.json'
        r=read(path)
        assert r['files']==pins[name] and r['format']==fmt
        summaries[arm]=dict(**analyze(r['rows'],'dev'),parameters=r['parameters'],digest=digest(path))
    def rank(arm):
        s=summaries[arm]
        return (-s['pairs'],-s['answers'],s['extra'],s['parameters'],ARMS[arm][1]!='chat',arm)
    best=min(summaries,key=rank)
    name,fmt=ARMS[best]
    founder=dict(id='GENESIS-01-001',arm=best,reference=pins[name],day=0,parent=None,
                 memories=[],experiences=[],updates=0,training_enabled=False)
    return dict(development=summaries,founder=founder)


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
