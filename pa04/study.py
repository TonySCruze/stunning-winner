from .prepare import *
from campus.learning import prepare_rows,path_loss
from campus.runtime import validate,CALLS
from life19.world import episode
from life14.study import predict
from collections import Counter


def develop(root):
    from lineage.smollm import torch,AutoTokenizer
    tok=AutoTokenizer.from_pretrained('models/SmolLM2-135M-Instruct',local_files_only=True)
    f=read(Path('research/PA-04-prompts.json'))['families']
    checks=[]
    for i,job in enumerate(examples(tok)):
        rows=list(prepare_rows(tok,job))
        assert job.rows[-1]['evidence'] and rows[0]['weight']==-1 and all(a['weight']==1 for a in rows[1:])
        for j,a in enumerate(rows[1:]):
            ref=f[f'{i}-{j}']
            assert [ref['system'],ref['user']]==[m['content'] for m in a['messages']]
            assert ref['reference_response']==a['turn']['text']
        checks.append(dict(order=job.o,weights=[a['weight'] for a in rows],tokens=[a['tokens'] for a in job.rows]))
    assert len(checks)==64
    gradients=[]
    for weight in (-1,1):
        for value in (0.,100.):
            z=torch.tensor([value,0.],requires_grad=True)
            loss=path_loss(torch,[(z,0)],weight)
            loss.backward()
            gradients.append([weight,value,loss.item(),z.grad.tolist()])
            assert torch.isfinite(z.grad).all() and (z.grad[0]>0 if weight<0 else z.grad[0]<=0)
    save(root/'checks.json',dict(coverage=checks,gradients=gradients))


def inputs(tok,k,cards,o):
    msgs=[]
    def capture(msg,i,f):
        if i==1:
            msgs.append(msg)
        return dict(text=wrong(o) if not i else intended(o,2 if o['kind']=='plant' else 1))
    episode(k,o,sandbox(),[],cards,0,capture)
    job=Job(k,o,cards,sandbox())
    for i,raw in enumerate(script(o)[:-1]):
        job.step(tok,lambda _:dict(text=raw))
        if not i:
            msgs.append(job.messages())
    msgs.append(job.messages())
    for msg in msgs[1:]:
        validate(tok,msg,job.task,False)
    return dict(zip(('legacy','candidate','apply'),msgs))


def natural(m,msg):
    from lineage.smollm import torch
    x=m.tokenizer.apply_chat_template(msg,add_generation_prompt=True)
    ids=torch.tensor([x])
    with torch.inference_mode():
        result=m.model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),do_sample=False,
                                max_new_tokens=40,pad_token_id=m.tokenizer.eos_token_id)
    new=result[0,len(x):].tolist()
    raw=m.tokenizer.decode(new,skip_special_tokens=True).strip()
    try:
        call=json.loads(raw)
    except ValueError:
        call=None
    return dict(ids=new,text=raw,valid=call in [json.loads(s) for s in CALLS],limit=len(new)==40)


def evaluate(root):
    from lineage.smollm import SmolLM
    from naturalstudy.study import state_hash
    m=SmolLM()
    m.model.eval()
    for arm,k,d in arms():
        if d:
            m.validate(Store(Path('runs/LIFE-18' if d==68 else 'runs/LIFE-19')/k).checkpoint(locks()[k]['day'+str(d)]))
        start=state_hash(m.layer)
        for i,(cards,o) in enumerate(probes()):
            file=root/f'{arm}-{i}.json'
            if file.exists():
                continue
            msgs=inputs(m.tokenizer,k,cards,o)
            turns={name:predict(m,msg) for name,msg in msgs.items()}
            free={name:natural(m,msgs[name]) for name in ('legacy','candidate')} if i in (0,4) else {}
            save(file,dict(order=o,messages=msgs,turns=turns,free=free,layer=start))
        assert state_hash(m.layer)==start
        print(arm,flush=True)


def arms():
    yield 'stock','willow',0
    for k in SEEDS:
        for d in (68,72):
            yield k+str(d),k,d


if __name__=='__main__':
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=='verify':
        from .score import score
        score(root)
    else:
        (develop if phase=='dev' else evaluate)(root)
