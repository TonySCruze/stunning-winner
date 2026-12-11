import sys
from pathlib import Path
import torch
from autoresearch.runner import read
from .data import cases,credit
from .design import ARMS, memory_for, schedule, STEPS, MAX_TOKENS
import json
from naturalstudy.study import state_hash
from naturalstudy.prepare import fingerprints
if __name__=='__main__':
    root=Path(sys.argv[1])
    assert fingerprints()==read(root/'reference.json')
    for phase in ('dev','test'):
        records=read(Path(sys.argv[2]))[phase]
        facts,controls=cases(phase)
        assert len({(r['arm'],r['stage'],r['i']) for r in records})==len(records)==54
        for r in records:
            i=r['i']
            q,target=(facts[i][2:] if i<4 else controls[i-4])
            assert (q,target)==(r['question'],r['target'])
            assert r['arm'] in ARMS and r['stage'] in range(3) and i in range(6)
            assert r['seed']==(2780 if phase=='dev' else 2980)+i
            assert r['memory']==memory_for(facts,i,r['stage'])
            assert r['memory_bytes']==(len(json.dumps(r['memory']).encode()) if r['memory'] else 0)
            assert r['history']==schedule(r['arm'],r['stage'])
            if r['arm']=='frozen':
                assert r['training_tokens']==0
                if i==0:
                    assert r['after']==next(x['after'] for x in records if x['arm']=='frozen' and x['stage']==0 and x['i']==0)
            labels=[f[3] for f in facts[i//2*2:i//2*2+2]] if i<4 else [target]
            for output in (r['system'],r['bare']):
                assert 0 < output['generated_tokens'] <= MAX_TOKENS
                assert output['credit']==credit(output['text'],target,labels)
            if r['stage'] and i==0 and r['arm']!='frozen':
                ck=torch.load(root/f"{phase}-{r['arm']}-{r['stage']}.pt",weights_only=True)
                import hashlib
                h=hashlib.sha256()
                for key,tensor in sorted(ck['layer'].items()):
                    h.update(key.encode()); h.update(tensor.numpy().tobytes())
                assert h.hexdigest()==ck['after']==r['after'] and ck['history']==r['history'] and len(r['history'])==STEPS
                assert ck['before']==next(x['after'] for x in records if x['arm']==r['arm'] and x['stage']==r['stage']-1 and x['i']==0)

        from .score import analyze
        if phase=='test':
            assert read(Path(sys.argv[2]))['analysis']==analyze(records)
        for stage in range(3):
            for i in range(6):
                group=[r for r in records if r["stage"]==stage and r["i"]==i]
                assert len({json.dumps(r["memory"],sort_keys=True) for r in group})==1
                assert len({r["system"]["input_tokens"] for r in group})==1
