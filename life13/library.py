import json
from life08.tools import Call,ROOMS,unique
from life10.world import invoke as depot,language as legacy

KEYS=('red','blue')
TOOLS=('search_knowledge','find_example')


def catalog(directory,examples):
    """One isolated shift. Both indexes are independent of the caller and its order."""
    cards={}
    for index,key in enumerate(KEYS):
        team=ROOMS[directory ^ index]
        room=ROOMS[examples ^ index]
        cards[key]={
            'search_knowledge':f'The {key} team occupies the {team} room.',
            'find_example':f'Worked example for this shift: A parcel of folders with a {key} stamp went to the {room} room. It was accepted.'}
    return cards


def language():
    yield from legacy()
    for name in TOOLS:
        for key in KEYS:
            yield Call(name=name,arguments=dict(query=key)).model_dump_json()


def invoke(raw,stock,memory,o):
    try:
        c=Call.model_validate(json.loads(raw,object_pairs_hook=unique))
    except (ValueError,TypeError):
        return dict(status='invalid_call')
    if c.name not in TOOLS:
        return depot(raw,stock,memory,o)
    key=c.arguments.get('query')
    if set(c.arguments)!={'query'} or key not in KEYS:
        return dict(status='invalid_arguments')
    return dict(status='entry',source=c.name,query=key,record=catalog(*o['indexes'])[key][c.name])
