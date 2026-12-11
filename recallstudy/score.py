import sys
from pathlib import Path
from autoresearch.runner import read,save

def summary(data,lock):
    rows=data['test']
    def hits(stage,arm,indices):
        return sum(r['system']['credit'] for r in rows if r['arm']==arm and r['stage']==stage and r['i'] in indices)
    base=hits(0,'combined',range(4))
    final=hits(2,'combined',range(4))
    passed=(final>base and final>=hits(2,'continued',range(4)) and
            all(not r['system']['credit'] or hits(2,'combined',[r['i']]) for r in rows if r['arm']=='combined' and ((r['stage']==0 and r['i']>=4) or (r['stage']==1 and r['i']<2))))
    brief=f'Combined learned facts {base}/4 to {final}/4. Directional prediction {bool(passed)}.'
    return dict(passed=bool(passed),brief=brief),brief
if __name__=='__main__':
    root=Path(sys.argv[1])
    save(Path(sys.argv[2]),{p:read(root/f'{p}.json') for p in ('dev','test')})
