import sys
from pathlib import Path
from life.world import Send
from .score import read,score

if __name__=='__main__':
    data=read(Path(sys.argv[2]))
    assert data==score(Path(sys.argv[1]))
    for h in data.values():
        for s in h['test'].values():
            for a,b in zip(s['rows'][::2],s['rows'][1::2]):
                assert a['expected']!=b['expected'] and a['item']==b['item']
                for r in (a,b):
                    t=r['turn']
                    assert r['done']==(not t['capped'] and Send.parse(t['text'])==Send(r['item'],r['expected']))
