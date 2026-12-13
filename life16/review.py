from .practice import run_practice,order,live_day
from life14.world import campus
from life14.lessons import intended,sandbox
from life14.library import Call


def examples():
    cards=campus(2311)
    state=dict(**sandbox(),day=60,memory=[])
    out={}
    for kind in ('plant','team','stamp'):
        o=order(cards,36,kind,0)
        fake=dict(day=36,closing=state,jobs=[dict(order=o,rows=[dict(done=False)])])
        def decide(msg,attempt,i):
            raw=intended(o,i)
            if attempt==0 and i==2:
                raw=Call(name='set_light',arguments=dict(level='low' if o['target']=='high' else 'high')).model_dump_json()
            out[f'{kind}-{attempt}-{i}']=(msg,intended(o,i))
            return dict(text=raw)
        run_practice([fake],[],cards,decide)
    for j in range(2):
        from .practice import jobs
        o=jobs(cards,61)[j]
        def waking(msg,i):
            raw=intended(o,i)
            out[f'wake-{j}-{i}']=(msg,raw)
            return dict(text=raw)
        from life14.world import episode
        episode(o,sandbox(),[],cards,waking)
    return out
