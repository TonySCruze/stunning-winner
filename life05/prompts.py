from random import Random
from life03.world import recall
from life02.world import prompt

SYSTEM = ("You work at a supply depot. Use today's room list to deliver the order.\n"
          "Each shipment uses one item. You have two attempts per order.\n"
          "Reply with one command: Send ITEM to ROOM")


def render(o,stock,previous,style):
    if style=='original':
        msg=prompt(o,stock,'')
        msg[0]['content']+='\nYesterday’s record (historical): '+recall(previous)
        return msg
    old=previous['order']
    def rooms(order):
        return '\n'.join(f"{t.title()} team: {r}" for t,r in order['roster'].items())
    memory=(f"Yesterday (day {old['day']})\n{rooms(old)}\n"
            f"The {old['team']} team requested {old['item']}.")
    for a in previous['attempts']:
        memory+=f"\nCommand: {a['turn']['text'][:120]}\nResult: {a['event']}"
    supplies=', '.join(f'{count} {item}' for item,count in stock.items())
    bulletin=(f"Today (day {o['day']})\nWeather: {o['weather']}\nStock: {supplies}\n"
              f"Current rooms\n{rooms(o)}")
    request=f"Order {o['day']}. Please send {o['item']} to the {o['team']} team."
    if style=='sections':
        return [dict(role='system',content=SYSTEM+'\n\n'+memory+'\n\n'+bulletin),
                dict(role='user',content=request)]
    assert style=='brief'
    return [dict(role='system',content=SYSTEM),dict(role='user',content=memory+'\n\n'+bulletin+'\n\n'+request)]


def cases(k,split):
    from .prepare import SEEDS
    from autoresearch.runner import read
    from pathlib import Path
    h=read(Path('research/LIFE-03.json'))[k]
    if split=='dev':
        for i in range(4):
            d=h['log'][i]
            prev=h['log'][i-1] if i else h['origin']['previous']
            stock=(prev['attempts'][-1]['after']).copy()
            item=d['order']['item']
            stock[item]=stock.get(item,0)+2
            assert render(d['order'],stock,prev,'original')==d['attempts'][0]['messages']
            yield d['order'],stock,prev
        return
    assert split=='test'
    rng=Random(SEEDS[k]+9000)
    for i in range(4):
        prev=h['log'][8+i]
        team=['red','blue'][i%2]
        teams=['red','blue'][::1-2*(i//2)]
        item=rng.choice(['ink','paper'])
        stock=prev['attempts'][-1]['after'].copy()
        stock[item]+=2
        weather=rng.choice(['sun','rain','fog'])
        for rooms in [('east','west'),('west','east')]:
            yield dict(day=prev['order']['day']+1,item=item,team=team,weather=weather,
                       roster=dict(zip(teams,rooms))),stock,prev
