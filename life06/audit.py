from pathlib import Path
import sys
from .score import read,score
from life.world import Send

if __name__=='__main__':
    root=Path(sys.argv[1])
    d=read(Path(sys.argv[2]))
    assert d==score(root)
    stock=d['dev']['models']['stock']
    for k,v in d['test']['models'].items():
        assert v['layer']==d['dev']['models'][k]['layer']
        assert v['fixed']==stock['fixed'] and v['signature']==stock['signature']
        for f in ('direct','combined'):
            hits=0
            for c,t in zip(d['test']['tasks'],v['turns']):
                assert len(t['ids'])==t['generated_tokens']<=96 and not t['prefix'] and not t['masks']
                if c['family']==f and not t['capped']:
                    hits+=Send.parse(t['text'])==Send(c['item'],c['room'])
            assert v['scores'][f]['done']==hits
