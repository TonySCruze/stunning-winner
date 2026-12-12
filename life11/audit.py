import sys
from pathlib import Path
from life10.audit import check
from .score import read,score

if __name__=='__main__':
    data=score(Path(sys.argv[1]))
    assert data==read(Path(sys.argv[2]))
    for h in data.values():
        for r in h.values():
            for t in r['turns']:
                check(t)
                assert abs(sum(t['tool_probs'].values())-1)<1e-5
                assert len(t['tool_probs'])==4
