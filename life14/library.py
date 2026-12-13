import json
from life08.tools import Call,ROOMS,unique
from life10.world import language as legacy,invoke as depot

COLORS=('red','blue','green','gold')
PLANTS=('mint','rose','fern','basil')
LEVELS=('low','high')
SEARCH='search_knowledge'
EXAMPLE='find_example'
LIGHT='set_light'
QUERIES={SEARCH:[q for x in COLORS for q in (x,x+' team')]+[q for x in PLANTS for q in (x,x+' plant')],
         EXAMPLE:[q for x in COLORS for q in (x,x+' stamp',x+' tag')]}


def catalog(rooms,tags,levels,stamps):
    cards=[]
    for i,c in enumerate(COLORS):
        for source,key,topic,text in [
            (SEARCH,c,'team',f'The {c} team occupies the {rooms[i]} room.'),
            (SEARCH,PLANTS[i],'plant',f'The {PLANTS[i]} plant has a {tags[i]} tag.'),
            (EXAMPLE,c,'stamp',f'A parcel with a {c} stamp went to the {stamps[i]} room.'),
            (EXAMPLE,c,'tag',f'A seedling with a {c} tag thrived under {levels[i]} light.')]:
            cards.append(dict(source=source,key=key,topic=topic,text=text,current=True))
            # Older records are independent of the current assignment.
            cards.append(dict(source=source,key=key,topic=topic,current=False,text={
                'team':f'The {c} team occupied the {ROOMS[i%2]} room.',
                'plant':f'The {PLANTS[i]} plant had a {COLORS[3-i]} tag.',
                'stamp':f'A {c} stamp went to the {ROOMS[1-i%2]} room.',
                'tag':f'A {c} tag used {LEVELS[i%2]} light.'}[topic]))
            if i%2:
                cards[-2:]=cards[-2:][::-1]
    return cards


def query(cards,source,term):
    parts=term.lower().split()
    if not parts:
        return []
    return [c for c in cards if c['source']==source and set(parts)<={c['key'],c['topic']}]


def language():
    yield from legacy()
    for name,terms in QUERIES.items():
        for q in terms:
            yield Call(name=name,arguments=dict(query=q)).model_dump_json()
    for level in LEVELS:
        yield Call(name=LIGHT,arguments=dict(level=level)).model_dump_json()


def invoke(raw,state,memory,o,cards):
    try:
        c=Call.model_validate(json.loads(raw,object_pairs_hook=unique))
    except (ValueError,TypeError):
        return dict(status='invalid_call')
    if c.name in QUERIES:
        term=c.arguments.get('query')
        if set(c.arguments)!={'query'} or term not in QUERIES[c.name]:
            return dict(status='invalid_arguments')
        rows=query(cards,c.name,term)
        return dict(status='entry',source=c.name,query=term,records=rows)
    if c.name==LIGHT:
        level=c.arguments.get('level')
        if set(c.arguments)!={'level'} or level not in LEVELS:
            return dict(status='invalid_arguments')
        if o['kind']!='plant':
            return dict(status='no_tray')
        state['lights'][o['key']]=level
        return dict(status='light',level=level)
    return depot(raw,state['stock'],memory,o)
