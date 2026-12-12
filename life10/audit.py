import sys,math
from pathlib import Path
from .score import score,read
from .world import language


def check(t):
    assert t['text'] in language() and len(t['ids'])==len(t['masks'])+t['forced']
    for s in t['masks']:
        assert s['chosen']==t['ids'][s['position']] and s['chosen'] in s['allowed']
        assert 0<s['prob']<=s['mass']<=1.00001


if __name__=='__main__':
    data=read(Path(sys.argv[2]))
    assert data==score(Path(sys.argv[1]))
    for h in data.values():
        for row,fit in zip(h['log'],h['fits']):
            assert len(row['history'])==3
            for a,e in zip(row['attempts'],fit['exposures']):
                t=a['turn']
                check(t)
                assert e['success']==(row['attempts'][-1]['done'] if a['result']['status'] in ('inventory','memory','customer') else a['done'])
                assert abs(e['logp']-sum(math.log(s['prob']/s['mass']) for s in t['masks']))<.001
        for r in h['test']:
            for a in r['attempts']:
                check(a['turn'])
