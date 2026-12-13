from .prepare import *
from .credit import components,feedback
from .train import fit
from life14.study import features,predict,monotonic
from life14.world import campus,episode,fade
from life14.lessons import sandbox,practice
from life14.library import Call,EXAMPLE
from life16.train import fit as baseline
from copy import deepcopy


def rose(h,act):
    state=deepcopy(h['log'][1]['closing'])
    return episode(h['log'][2]['jobs'][0]['order'],state,fade(state['memory'],63),h['meta']['cards'],act)


def diagnostic(m,h):
    import torch
    msg=h['log'][2]['jobs'][0]['rows'][1]['messages']
    turn=predict(m,msg)
    scores={}
    for color in ('green','blue'):
        raw=Call(name=EXAMPLE,arguments=dict(query=color+' tag')).model_dump_json()
        row=dict(messages=msg,turn=dict(text=raw))
        _,_,choices,_,hidden,_=next(features(m,[row]))
        components(row,choices,m.tokenizer)
        with torch.no_grad():
            p=[float((m.model.lm_head.weight[opts]@hidden[0,pos]).softmax(0)[i]) for pos,opts,i in choices]
        assert abs(p[0]-turn['tool_probs'][EXAMPLE])<1e-4
        scores[color]=p[1]*p[2]
    return dict(turn=turn,conditional=scores,job=rose(h,lambda msg,i:predict(m,msg)))


def develop(m,root):
    import torch
    h,f,a,b,fixed=inputs()
    m.validate(old.checkpoint(f['parent']))
    start=monotonic()
    bank=list(features(m,a+b))
    secs=monotonic()-start
    n=len(a)
    labels={n+i:feedback(b[i],bank[n+i][2],m.tokenizer) for i in (1,2)}
    for arm in arms:
        folder=root/arm
        folder.mkdir(exist_ok=True)
        file=folder/'fit.json'
        if file.exists():
            continue
        m.validate(old.checkpoint(f['parent']))
        if arm=='original':
            r=baseline(m,bank,folder,'alder',62,'light',n)
            assert r['losses']==f['losses']
            def fingerprint(path):
                return torch.load(path,map_location='cpu',weights_only=True)['after']
            assert fingerprint(folder/'latest.pt')==fingerprint(old.checkpoint(f['sha']))
        else:
            corrected=bank[:n]+[(*x[:-1],s) for x,s in zip(bank[n:],fixed,strict=True)]
            r=fit(m,corrected,folder,'alder',62,'light',n,labels) if arm=='split' else baseline(m,corrected,folder,'alder',62,'light',n)
        m.validate(Store(folder).checkpoint(r['sha']))
        save(file,dict(**r,diagnostic=diagnostic(m,h),shared_features=secs))
        print(arm,flush=True)


def probes():
    cards=campus(2371)
    for kind in ('direct','dated','team','stamp','plant'):
        for i in range(4) if kind=='plant' else (0,3):
            o,mem=practice(cards,97,kind,i)
            yield dict(o,lead='Kindly'),mem,cards


def test(m,root):
    for arm,sha in read(Path('research/LIFE-17-choices.json'))['endpoints'].items():
        file=root/f'test-{arm}.json'
        if file.exists():
            continue
        m.validate(Store(root/arm).checkpoint(sha))
        rows=[episode(o,sandbox(),mem,cards,lambda msg,i:predict(m,msg)) for o,mem,cards in probes()]
        save(file,dict(sha=sha,episodes=rows))


if __name__=='__main__':
    root,split=Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        score(root)
    else:
        from lineage.smollm import SmolLM
        m=SmolLM()
        m.model.eval()
        (develop if split=='dev' else test)(m,root)
