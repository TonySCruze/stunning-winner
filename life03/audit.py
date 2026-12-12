import sys,math
from pathlib import Path
from autoresearch.runner import read
from .score import score

if __name__=='__main__':
    data=read(Path(sys.argv[2]))
    assert data==score(Path(sys.argv[1]))
    for h in data.values():
        for d,f in zip(h['log'],h['fits']):
            for a,e in zip(d['attempts'],f['exposures']):
                assert 'Yesterday' in a['messages'][0]['content']
                assert not a['turn']['masks'] and not a['turn']['prefix']
                expected=-e['logp'] if a['done'] else -math.log(-math.expm1(min(-1e-7,e['logp'])))
                assert math.isclose(e['loss'],expected,abs_tol=1e-10)
        for t in h['tests']:
            assert all(d['order']['item'] not in ('paper','ink') for d in t['log'])
            assert all('Yesterday' not in a['messages'][0]['content'] for d in t['log'] for a in d['attempts'])
