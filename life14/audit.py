from .score import score,read,sys,Path
from .library import language


def check(t):
    assert t['text'] in language() and len(t['ids'])==len(t['masks'])+t['forced']
    assert len(t['tool_probs'])==7 and abs(sum(t['tool_probs'].values())-1)<1e-5
    for s in t['masks']:
        assert s['chosen']==t['ids'][s['position']] and s['chosen'] in s['allowed']
        assert 0<s['prob']<=s['mass']<=1.00001

if __name__=='__main__':
    data=score(Path(sys.argv[1]))
    assert data==read(Path(sys.argv[2]))
    for h in data.values():
        for jobs in [r['jobs'] for r in h['log']]+[t['episodes'] for t in h['tests']]:
            for ep in jobs:
                for a in ep['rows']:
                    check(a['turn'])
