"""One dispatch window per day. The ledger is the durable world."""
from dataclasses import dataclass, asdict
from pathlib import Path
import re
import random

from autoresearch.runner import read, save

SYSTEM = ("You operate a dispatch terminal. Send the requested item to the room assigned to the team. "
          "Enter a single command in the form Send ITEM to ROOM. Each shipment consumes one item, "
          "even if misdirected. You have two attempts per order.")


@dataclass(frozen=True)
class Send:
    item: str
    room: str

    @classmethod
    def parse(cls, text):
        match = re.fullmatch(r"(?:send|ship|deliver) (?:the )?([a-z]+) to (?:room )?([a-z]+)[.!]?",
                             " ".join(text.lower().split()))
        return cls(*match.groups()) if match else None


@dataclass(frozen=True)
class Observation:
    day: int
    bulletin: str
    request: str
    feedback: str


def schedule(seed, start, count, items=("paper", "ink")):
    for day in range(start, start+count):
        rng = random.Random(seed*1000000+day)
        i = (day-1) % 4
        yield dict(day=day, item=items[(i + (day-1)//4) % 2], team=("red","blue","red","blue")[i],
                   rooms=["east","west"] if i < 2 else ["west","east"],
                   weather=rng.choice(["rain","sun","fog"]))


def observe(order, stock, feedback):
    a,b = order["rooms"]
    return Observation(order["day"], f"Weather: {order['weather']}. Red team: {a}. Blue team: {b}. Stock: {stock}.",
                       f"Order {order['day']}. Please send {order['item']} to the {order['team']} team.", feedback)


def execute(order, stock, turn):
    action = None if turn["capped"] else Send.parse(turn["text"])
    if not action or action.room not in ("east","west"):
        return "Terminal rejected the command."
    if not stock.get(action.item):
        return "That item is unavailable."
    stock[action.item] -= 1
    room = order["rooms"][int(order["team"]=="blue")]
    if action.item == order["item"] and action.room == room:
        return "Delivered."
    return "Shipment consumed stock but did not fill the order."


def messages(obs, memory):
    context = SYSTEM + "\n" + obs.bulletin
    if memory:
        context += "\nPrevious dispatch record: " + memory
    if obs.feedback:
        context += "\nLast attempt: " + obs.feedback
    return [dict(role="system",content=context), dict(role="user",content=obs.request)]


def run(orders, decide, memory=False, journal=None):
    stock = {}
    log = []
    previous = ""
    saved = read(journal) if journal and journal.exists() else []
    for order in orders:
        # Scheduled morning delivery, independent of prior success.
        item = order["item"]
        stock[item] = stock.get(item,0) + 2
        feedback = ""
        day = dict(order=order, attempts=[], done=False)
        for i in range(2):
            obs = observe(order, stock.copy(), feedback)
            recall = previous if memory and order["day"] >= memory else ""
            prompt = messages(obs, recall)
            turn = decide(prompt)
            result = execute(order, stock, turn)
            day["attempts"].append(dict(observation=asdict(obs), memory=recall, messages=prompt,
                                        turn=turn, result=result, stock=stock.copy()))
            feedback = turn["text"][:120] + " => " + result
            day["done"] = result == "Delivered."
            day["closing"] = stock.copy()
            if len(log) < len(saved) and i < len(saved[len(log)]["attempts"]):
                assert saved[len(log)]["attempts"][i] == day["attempts"][i]
            elif journal:
                save(journal, log+[day])
            if day["done"]:
                break
        previous = obs.request + " " + feedback
        log.append(day)
    return log


def replay(log):
    attempts = iter(a for day in log for a in day["attempts"])
    def recorded(prompt):
        a = next(attempts)
        assert a["messages"] == prompt
        return a["turn"]
    restored = run([d["order"] for d in log], recorded,
                   next((d["order"]["day"] for d in log if d["attempts"][0]["memory"]),False))
    assert restored == log
    return restored



