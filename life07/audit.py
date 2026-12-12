import sys
from pathlib import Path
from .score import score,read
from life.world import Send

if __name__=='__main__':
    d=read(Path(sys.argv[2]))
    assert d==score(Path(sys.argv[1]))
    fixed=set()
    for split,h in d.items():
        assert len({c['messages'][1]['content'] for c in h['tasks']})==len(h['tasks'])
        for r in h['models'].values():
            fixed.add(r['fixed'])
            hits=0
            for c,t in zip(h['tasks'],r['turns']):
                assert not t['prefix'] and not t['masks'] and len(t['ids'])==t['generated_tokens']<=96
                p=t['diagnostic']
                assert 0<p['east']+p['west']<=1.000001
                if c['old'] and c['old']!=c['room']:
                    hits+=not t['capped'] and Send.parse(t['text'])==Send(c['item'],c['room'])
            assert hits==r['scores']['conflict']['hits']
    assert len(fixed)==1
