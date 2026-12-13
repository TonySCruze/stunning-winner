from .choose import *
from life14.audit import check


def score(root):
    from lineage.smollm import AutoTokenizer
    tok=AutoTokenizer.from_pretrained('models/SmolLM2-135M-Instruct',local_files_only=True)
    assert choose(root)==read(Path('research/PA-05-choices.json'))
    out={}
    for k in SEEDS:
        rows=[]
        for i,cards,o,msgs in scenarios(tok,k):
            r=read(root/f'{k}-{i}.json')
            assert r['messages']==msgs and r['order']==o
            for key,t in r['turns'].items():
                check(t)
                assert tok.decode(t['ids'])==t['text']
                job=(Job if key=='control' else ObservationJob)(k,o,cards,sandbox())
                for raw in script(o)[:-1] if key=='apply' else [wrong(o)]:
                    job.step(tok,lambda _:dict(text=raw))
                a=job.step(tok,lambda _:t)
                t.update(correct=a['done'],repeat=t['text']==wrong(o),lookup=a['status']=='entry' and a['credit']=='progress')
            rows.append(r)
        counts={mode:{field:sum(r['turns'][mode][field] for r in rows) for field in ('correct','repeat','lookup')}
                for mode in ('apply','control','plain')}
        pairs=sum(all(r['turns']['apply']['correct'] for r in rows[i:i+2]) for i in range(0,16,2))
        out[k]=dict(rows=rows,counts=counts,pairs=pairs)
    return out


def summary(data,choices):
    def passed(h):
        c=h['counts']
        return c['plain']['lookup']>=10 and c['plain']['repeat']<c['control']['repeat'] and h['pairs']>=5
    ok=all(passed(h) for h in data.values())
    brief='PA-05 readiness '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
