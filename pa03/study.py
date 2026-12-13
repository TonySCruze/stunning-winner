from .prepare import *
from life19.study import batch,prior
from life19.choose import history
from life14.study import predict,branches
from autoresearch.campus_review import inspect_prompt,require_ready
from collections import Counter


def inventory(tok,k):
    h=history(ROOT,k)
    log=prior(k)
    paths=[tok.encode(s,add_special_tokens=False) for s in language()]
    out=[]
    train=[]
    for row,sim in zip(h['log'],h['practice'],strict=True):
        log.append(row)
        awake,dream=batch(k,log,sim)
        for i,a in enumerate(awake+dream):
            msg=a['messages']
            task=msg[1]['content'].split('CURRENT TASK\n')[1].splitlines()[0]
            stat=inspect_prompt(tok,msg,task,a['turn']['text'],i>=len(awake))
            train.append(dict(**stat,day=row['day'],negative=a['joint'],weight=a['factor']*(0.25 if i>=len(awake) else 1)))
        assert sum(x['total'] for x in train if x['day']==row['day'])*3==h['fits'][row['day']-69]['tokens']
        for ep in row['jobs']+sim['attempts']:
            for i,a in enumerate(ep['rows']):
                t=a['turn']
                msg=a['messages']
                stat=inspect_prompt(tok,msg,request(ep['order']),t['text'],ep['sim'])
                assert t['input_tokens']==stat['tokens'] and tok.decode(t['ids'])==t['text']
                ids=t['ids']
                assert [(j,opts) for j in range(len(ids)) if len(opts:=branches(paths,ids[:j]))>1]==[(v['position'],v['allowed']) for v in t['masks']]
                u=msg[1]['content']
                out.append(dict(**stat,sim=ep['sim'],day=row['day'],step=i,action_copies=u.count(ep['rows'][i-1]['action']) if i else 0,
                                history=len(tok.encode(u.split('RECENT ACTIONS\n')[1].split('\n\n')[0],add_special_tokens=False)),
                                recall=a['result']['status']=='memory',tool_top_allowed=t['masks'][0]['top'] in t['masks'][0]['allowed'],
                                tool_mass=t['masks'][0]['mass'],negative=a['joint'],sampled='sample_probability' in t['masks'][0]))
    return dict(actions=out,training=train)


def develop(root):
    from lineage.smollm import AutoTokenizer
    tok=AutoTokenizer.from_pretrained('models/SmolLM2-135M-Instruct',local_files_only=True)
    for k in SEEDS:
        save(root/f'{k}.json',inventory(tok,k))
    transcripts={}
    for key,msg,ref in reviews():
        if key.endswith('brief'):
            require_ready(tok,msg,msg[1]['content'].splitlines()[-1],ref)
        transcripts[key]=tok.apply_chat_template(msg,tokenize=False,add_generation_prompt=True)
    save(root/'rendered.json',transcripts)


def evaluate(root):
    from lineage.smollm import SmolLM
    m=SmolLM()
    m.model.eval()
    for k,sha in meta().items():
        m.validate(Store(ROOT/k).checkpoint(sha))
        for j,(case,msgs) in enumerate(cases(k)):
            path=root/f'{k}-{j}.json'
            if path.exists():
                continue
            turns={}
            for arm,msg in msgs.items():
                turns[arm]=predict(m,msg)
            save(path,dict(case=case,messages=msgs,turns=turns))
            print(k,j,flush=True)


if __name__=='__main__':
    root,phase=Path(sys.argv[1]),sys.argv[2]
    if phase=='verify':
        from .score import score
        score(root)
    else:
        (develop if phase=='dev' else evaluate)(root)
