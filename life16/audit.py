from .score import score,read,sys,Path
from life14.audit import check


if __name__=='__main__':
    data=score(Path(sys.argv[1]))
    assert data==read(Path(sys.argv[2]))
    for h in data.values():
        for jobs in [s['attempts'] for s in h['practice']]+[r['jobs'] for r in h['log']]+[t['episodes'] for t in h['tests'].values()]:
            for ep in jobs:
                for a in ep['rows']:
                    check(a['turn'])
