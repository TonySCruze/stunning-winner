from random import Random
from itertools import product
from life02.world import apply,prompt
from .prepare import SEEDS

DAYS=16
SNAPS=(0,8,16)


def orders(k,protected=False):
    rng=Random(SEEDS[k]+(5000 if protected else 0))
    goods=['paper','ink']
    teams=['red','blue']
    cells=list(product(range(2),repeat=4))
    if protected:
        goods=rng.sample('socks beans cups tiles towels shoes'.split(),2)
        teams=rng.sample('white purple brown yellow'.split(),2)
        cells=[(i,t,i^t,i) for i,t in product(range(2),repeat=2)]
    rng.shuffle(cells)
    for j,(i,t,r,b) in enumerate(cells,13):
        rooms=['east','west'][::1-2*r]
        yield dict(day=j,item=goods[i],team=teams[t],roster=dict(list(zip(teams,rooms))[::1-2*b]),
                   weather=rng.choice(['sun','fog','rain']))


def recall(previous):
    o=previous['order']
    history=[f"Day {o['day']}: {o['roster']}. {o['team']} requested {o['item']}."]
    for a in previous['attempts']:
        history.append(a['turn']['text'][:120]+' then '+a['event'])
    return ' '.join(history).replace('<','(').replace('>',')')


def day(order,initial,previous,decide):
    stock=initial.copy()
    stock[order['item']]=stock.get(order['item'],0)+2
    feedback=''
    attempts=[]
    for _ in range(2):
        msg=prompt(order,stock,feedback)
        if previous:
            msg[0]['content']+='\nYesterday’s record (historical): '+recall(previous)
        turn=decide(msg)
        done,event=apply(order,stock,turn,'A')
        attempts.append(dict(messages=msg,turn=turn,event=event,done=done,after=stock.copy()))
        if done:
            break
        feedback=turn['text'][:120]+' then '+event
    return dict(order=order,attempts=attempts)


def replay(order,stock,previous,row):
    it=iter(row['attempts'])
    assert day(order,stock,previous,lambda _:next(it)['turn'])==row
    return row['attempts'][-1]['after']


