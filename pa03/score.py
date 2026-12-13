from .choose import *
from life14.audit import check


def score(root):
    locks=choose(root)
    assert locks==read(Path('research/PA-03-choices.json'))
    out={}
    for k in SEEDS:
        trials=[]
        for j,(case,msgs) in enumerate(cases(k)):
            data=read(root/f'{k}-{j}.json')
            assert case==data['case'] and msgs==data['messages'] and list(data['turns'])==list(ARMS)
            o=case['order']
            stats={}
            for arm,t in data['turns'].items():
                check(t)
                state=sandbox()
                if case['light']:
                    state['lights'][o['key']]=case['light']
                for _ in range(case['retries']):
                    invoke(case['failed'],state,[],o,campus(2729))
                raw=t['text']
                r=invoke(raw,state,[],o,campus(2729))
                _,_,_,signs,done,_=outcome(o,r,json.loads(raw),{},0)
                stats[arm]=dict(tokens=t['input_tokens'],repeat=raw==case['failed'],correct=done,
                                lookup=r['status']=='entry' and all(signs),copy=bool(case['light'] and r.get('level')==case['light']))
            trials.append(dict(**data,stats=stats))
        out[k]=dict(trials=trials,**read(root/f'{k}.json'))
    return out


def summary(data,choices):
    def passed(h):
        def count(arm,field,retry):
            return sum(x['stats'][arm][field] for x in h['trials'] if bool(x['case']['retries'])==retry)
        return count('brief','repeat',True)<count('original','repeat',True) and count('brief','lookup',False)>=count('original','lookup',False)
    ok=all(passed(h) for h in data.values())
    brief='PA-03 concise prompt prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
