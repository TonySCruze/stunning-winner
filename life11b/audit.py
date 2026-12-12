from .score import score,sys,Path,read
from life10.audit import check

if __name__=='__main__':
    data=score(Path(sys.argv[1]))
    assert data==read(Path(sys.argv[2]))
    for h in data.values():
        for r in h.values():
            for row in r['rows']:
                for a in row:
                    check(a['turn'])
