import sys
from pathlib import Path
import torch
from autoresearch.runner import read
from .data import cases,credit
from naturalstudy.study import state_hash
from naturalstudy.prepare import fingerprints
if __name__=='__main__':
    root=Path(sys.argv[1])
    assert fingerprints()==read(root/'reference.json')
    for phase,records in read(Path(sys.argv[2])).items():
        facts,controls=cases(phase)
        assert len({(r['arm'],r['stage'],r['i']) for r in records})==len(records)==36
        for r in records:
            i=r['i']
            q,target=(facts[i][2:] if i<4 else controls[i-4])
            assert (q,target)==(r['question'],r['target'])
            labels=[f[3] for f in facts[i//2*2:i//2*2+2]] if i<4 else [target]
            for output in (r['system'],r['bare']):
                assert output['credit']==credit(output['text'],target,labels)
            if r['stage'] and i==0:
                ck=torch.load(root/f"{phase}-{r['arm']}-{r['stage']}.pt",weights_only=True)
                import hashlib
                h=hashlib.sha256()
                for key,tensor in sorted(ck['layer'].items()):
                    h.update(key.encode()); h.update(tensor.numpy().tobytes())
                assert h.hexdigest()==ck['after']==r['after'] and ck['history']==r['history'] and len(r['history'])==8
                assert ck['before']==next(x['after'] for x in records if x['arm']==r['arm'] and x['stage']==r['stage']-1 and x['i']==0)
