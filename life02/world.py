from itertools import product
from random import Random
from autoresearch.runner import read, save
from life.world import Send, SYSTEM, Observation, messages

SEEDS = {"willow": 521, "alder": 683}


def schedule(k, split):
    rng = Random(SEEDS[k] + {"practice":0,"dev":1000,"test":2000}[split])
    if split == "test":
        goods = rng.sample("rope paint books fruit pens cloth glass wood".split(),2)
        teams = rng.sample("green gold silver black orange pink".split(),2)
        cells = list(product(range(2),repeat=4))
        rng.shuffle(cells)
        start = 17
    else:
        goods = ["paper","ink"] if split=="practice" else ["tape","chalk"]
        teams = ["red","blue"]
        cells = [(0,0,0,0),(1,1,0,0),(0,0,1,1),(1,1,1,1)]
        if split=="dev":
            cells = [(1-i,t,r,1-b) for i,t,r,b in cells]
        start = 9 if split=="practice" else 13
    days = []
    for n,(i,t,r,b) in enumerate(cells,start):
        rooms = ["east","west"] if not r else ["west","east"]
        entries = list(zip(teams,rooms))
        days.append(dict(day=n, item=goods[i], team=teams[t], roster=dict(entries[::1-2*b]),
                         weather=rng.choice(["sun","fog","rain"])))
    return days


def prompt(order,stock,feedback):
    roster = " ".join(f"{t.title()} team: {r}." for t,r in order["roster"].items())
    obs = Observation(order["day"],f"Weather: {order['weather']}. {roster} Stock: {stock}.",
                      f"Order {order['day']}. Please send {order['item']} to the {order['team']} team.",feedback)
    return messages(obs,"")


def apply(order,stock,turn,arm):
    action = None if turn["capped"] else Send.parse(turn["text"])
    target = order["roster"][order["team"]]
    done = False
    if not action or action.room not in ("east","west"):
        event,reason = "No shipment left the depot.","The terminal could not read the command or room."
    elif not stock.get(action.item):
        event,reason = "No shipment left the depot.","The requested stock was unavailable."
    else:
        stock[action.item] -= 1
        event = f"{action.item.capitalize()} arrived in {action.room}."
        done = action.item==order["item"] and action.room==target
        reason = ("The shipment contained the wrong item." if action.item!=order["item"]
                  else "The shipment went to the other team's room.")
    event += f" {order['team'].title()} team's order is " + ("filled." if done else "still open.")
    if arm in ("B","C"):
        event += " Success." if done else " Unsuccessful."
    if arm=="C" and not done:
        event += " " + reason
    return done,event


def run(days,initial,arm,decide,path=None):
    stock = initial.copy()
    past = read(path) if path and path.exists() else []
    assert len(past)<=len(days)
    log = []
    for j,order in enumerate(days):
        item = order["item"]
        stock[item] = stock.get(item,0)+2
        row = dict(order=order, attempts=[])
        feedback = ""
        for i in range(2):
            msg = prompt(order,stock,feedback)
            old = past[j]["attempts"] if j<len(past) else []
            turn = old[i]["turn"] if i<len(old) else decide(msg)
            before = stock.copy()
            done,event = apply(order,stock,turn,arm)
            a = dict(messages=msg,turn=turn,before=before,after=stock.copy(),event=event,done=done)
            row["attempts"].append(a)
            if i<len(old):
                assert a==old[i] and order==past[j]["order"]
            elif path:
                save(path,log+[row])
            feedback = turn["text"][:120]+" => "+event
            if done:
                break
        log.append(row)
    return log


def replay(days,initial,arm,log):
    turns = iter(a["turn"] for d in log for a in d["attempts"])
    assert run(days,initial,arm,lambda _:next(turns))==log
    return log


def closing(log):
    return log[-1]["attempts"][-1]["after"]


def metrics(log):
    retries = [d["attempts"] for d in log if len(d["attempts"])==2]
    teams = sorted({d["order"]["team"] for d in log})
    return dict(first=len(log)-len(retries), misses=len(retries),
                recovered=sum(a[1]["done"] for a in retries),
                repeated=sum(a[0]["turn"]["text"]==a[1]["turn"]["text"] for a in retries),
                done=sum(d["attempts"][-1]["done"] for d in log),
                by_team={t:sum(d["attempts"][-1]["done"] for d in log if d["order"]["team"]==t) for t in teams},
                curve=["first" if len(d["attempts"])==1 else "retry" if d["attempts"][-1]["done"]
                       else "miss" for d in log])
