from .prepare import *
from campus.runtime import validate
from life14.world import request
from life14.study import predict


def develop(root):
    from lineage.smollm import AutoTokenizer
    tok=AutoTokenizer.from_pretrained('models/SmolLM2-135M-Instruct',local_files_only=True)
    f=read(Path('research/PA-05-prompts.json'))['families']
    checks=[]
    for i,cards,o,versions in scenarios(tok,'willow',True):
        for key,m in versions.items():
            r=f[str(i)+key]
            assert [r['system'],r['user']]==[a['content'] for a in m]
            assert r['reference_response']==script(o)[-1 if key=='apply' else 1]
            checks.append(validate(tok,m,request(o),False))
    save(root/'checks.json',checks)


def evaluate(root):
    from lineage.smollm import SmolLM
    from naturalstudy.study import state_hash
    m=SmolLM()
    m.model.eval()
    for k,sha in meta().items():
        m.validate(Store(ROOT/k).checkpoint(sha))
        start=state_hash(m.layer)
        for i,cards,o,versions in scenarios(m.tokenizer,k):
            dest=root/f'{k}-{i}.json'
            if not dest.exists():
                for msg in versions.values():
                    validate(m.tokenizer,msg,request(o),False)
                save(dest,dict(order=o,messages=versions,turns={key:predict(m,v) for key,v in versions.items()}))
        assert state_hash(m.layer)==start


if __name__=='__main__':
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=='verify':
        from .score import score
        score(root)
    else:
        (develop if phase=='dev' else evaluate)(root)
