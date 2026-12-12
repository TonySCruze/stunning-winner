from pathlib import Path
import sys
from autoresearch.runner import read
from .score import score

if __name__=='__main__':
    data=read(Path(sys.argv[2]))
    assert score(Path(sys.argv[1]))==data
    for pair in data.values():
        for s in pair.values():
            first=[c for c in s['cases'] if not c['retry']]
            assert len(first)==16 and sum(c['room']=='east' for c in first)==8
            for c in first:
                team=c['messages'][1]['content'].split()[-2]
                assert f"{team.title()} team: {c['room']}." in c['messages'][0]['content'].splitlines()[1]
