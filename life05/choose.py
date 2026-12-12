from pathlib import Path
import sys
from autoresearch.runner import read,save,digest
from life02.world import apply
from life.world import Send
from .study import STYLES,SEEDS,cases,render,parent


def evaluate(root,k,split,style):
    path=root/f'{split}-{k}-{style}.json'
    rows=read(path)
    tasks=list(cases(k,split))
    assert len(rows)==len(tasks)==(4 if split=='dev' else 8)
    for row,(o,s,p) in zip(rows,tasks):
        assert row['messages']==render(o,s,p,style)
        turn=row['turn']
        assert not turn['prefix'] and not turn['masks'] and len(turn['ids'])==turn['generated_tokens']<=192
        done,event=apply(o,s.copy(),turn,'A')
        a=Send.parse(turn['text']) if not turn['capped'] else None
        row.update(done=done,event=event,valid=bool(a and a.room in ('east','west') and s.get(a.item)),
                   expected=o['roster'][o['team']],item=o['item'])
    return dict(rows=rows,sha=digest(path),done=sum(r['done'] for r in rows),
                valid=sum(r['valid'] for r in rows),
                pairs=sum(a['done'] and b['done'] for a,b in zip(rows[::2],rows[1::2])) if split=='test' else None)


def choose(root):
    parents=read(root/'parents.json')
    assert parents=={k:parent(k).name for k in SEEDS}
    stats={k:{s:{key:v for key,v in evaluate(root,k,'dev',s).items() if key!='rows'}
              for s in STYLES} for k in SEEDS}
    winner=max(('brief','sections'),key=lambda s:tuple(sum(stats[k][s][key] for k in SEEDS)
                                                        for key in ('done','valid')))
    return dict(parents=parents,dev=stats,selected=winner)


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
