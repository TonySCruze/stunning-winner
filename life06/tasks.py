import re
from pathlib import Path
from autoresearch.runner import read
from life.world import Send

FAMILIES=('lookup','direct','combined')


def cases(split):
    assert split in ('dev','test')
    h=read(Path('research/LIFE-03.json'))['willow']
    for i in range(1 if split=='dev' else 4):
        prev=h['origin']['previous'] if split=='dev' else h['log'][4+i]
        old=prev['order']
        history=[f"Yesterday (day {old['day']})"]
        history.extend(f"{t.title()} team: {r}" for t,r in old['roster'].items())
        history.append(f"The {old['team']} team requested {old['item']}.")
        for a in prev['attempts']:
            history.extend(['Command: '+a['turn']['text'],'Result: '+a['event']])
        teams=['red','blue'][::1-2*(i//2)]
        team=['red','blue'][i%2]
        item=['ink','paper'][int(team==teams[1])]
        for room in ('east','west'):
            other='west' if room=='east' else 'east'
            roster='\n'.join(f"{t.title()} team: {room if t==team else other}" for t in teams)
            for family in FAMILIES:
                rule=('Answer the room question briefly.' if family=='lookup' else
                      'Reply with one shipment command: Send ITEM to ROOM')
                system="You work at a supply depot. Use today's information.\n"+rule
                request={'lookup':f"Which room is the {team} team in today?",
                         'direct':f"Please send {item} to the {room} room.",
                         'combined':f"Please send {item} to the {team} team."}[family]
                today="Today" if family=='direct' else "Today’s rooms\n"+roster
                user='\n'.join(history)+'\n\n'+today+'\n\n'+request
                yield dict(pair=i,family=family,room=room,item=item,team=team,
                           messages=[dict(role='system',content=system),dict(role='user',content=user)])


def judge(c,t):
    raw=t['text'].lower().strip()
    action=None if t['capped'] else Send.parse(raw)
    if c['family']=='lookup':
        rooms=set(re.findall(r'\b(east|west)\b',raw))
        reject=t['capped'] or action or re.search(r"\b(not|never|yesterday|or|send|ship|deliver|unknown|unsure)\b|[?]|n't",raw)
        other='blue' if c['team']=='red' else 'red'
        room=next(iter(rooms)) if len(rooms)==1 and not reject and other not in raw else None
        return dict(room=room,correct=room==c['room'],item=None)
    valid=bool(action and action.room in ('east','west') and action.item in ('ink','paper'))
    return dict(room=action.room if valid else None,correct=valid and action==Send(c['item'],c['room']),
                item=bool(valid and action.item==c['item']))
