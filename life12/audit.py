from .score import score,read,sys,Path
from life10.audit import check

if __name__=='__main__':
    data=score(Path(sys.argv[1]))
    assert data==read(Path(sys.argv[2]))
    for h in data.values():
        for log in h['logs'].values():
            for ep in log['episodes']:
                for a in ep['rows']:
                    check(a['turn'])
                    assert 'Practice note:' not in str(a['messages']) and 'Earlier practice' not in str(a['messages'])
