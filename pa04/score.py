from .choose import *
from .study import arms,inputs
from life14.audit import check
from life14.library import invoke


def score(root):
    from lineage.smollm import AutoTokenizer
    tok=AutoTokenizer.from_pretrained('models/SmolLM2-135M-Instruct',local_files_only=True)
    assert choose(root)==read(Path('research/PA-04-choices.json'))
    data={}
    for arm,k,d in arms():
        rows=[]
        for i,(cards,o) in enumerate(probes()):
            r=read(root/f'{arm}-{i}.json')
            assert r['order']==o and r['messages']==inputs(tok,k,cards,o)
            for mode,t in r['turns'].items():
                check(t)
                assert tok.decode(t['ids'])==t['text']
                job=Job(k,o,cards,sandbox())
                for raw in script(o)[:-1] if mode=='apply' else [wrong(o)]:
                    job.step(tok,lambda _:dict(text=raw))
                a=job.step(tok,lambda _:t)
                t.update(repeat=t['text']==wrong(o),lookup=a['status']=='entry' and a['credit']=='progress',correct=a['done'])
            rows.append(r)
        data[arm]=dict(rows=rows,counts={mode:{field:sum(r['turns'][mode][field] for r in rows)
                         for field in ('repeat','lookup','correct')} for mode in ('legacy','candidate','apply')})
    return data


def summary(data,choices):
    def passed(c):
        a=c['candidate']
        return a['lookup']>=6 and a['lookup']>c['legacy']['lookup'] and a['repeat']<2 and c['apply']['correct']>=6
    ok=all(passed(data[k+'72']['counts']) for k in SEEDS)
    brief='PA-04 readiness '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
