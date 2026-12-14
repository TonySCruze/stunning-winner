from genesis08.world import initial as depot, advance, ARMS, LIMIT, TOOLS
from genesis07.world import build
from genesis06.world import lessons as rehearsal
from genesis05.train import call
from genesis05.world import parse

LIBRARY = [
    dict(type='function',function=dict(name=name,description=description,
        parameters=dict(type='object',properties={arg:dict(type='string')},required=[arg],additionalProperties=False)))
    for name,arg,description in [
        ('lookup','parcel','Look up the shelf for a return parcel by book title.'),
        ('place','bin','Check the book in by placing it on the named shelf.')]
]


def tools(c):
    return LIBRARY if c.get('library') else TOOLS


def make(item,colors,i,kind,j,library):
    c = build(item,colors.split(),'visible' if kind=='stop' else kind,i,j,i%2)
    c.update(kind=kind,library=library)
    if library:
        note = {'visible':f"The catalog lists {c['target']}.",
                'stop':f"The catalog lists {c['target']}.",
                'rejected':f"The librarian rejected shelf {c['wrong']}.",
                'missing':'The shelf code is missing.',
                'history':'The shelf code is missing.'}[kind]
        c['user']=f"Check in the book {item}. Available shelves are {', '.join(c['bins'])}. {note}"
    return c


def transition(chat,c,row):
    if not c['library'] or c['kind']=='stop':
        return advance(chat,c,row)
    event,_ = advance(chat,c,row)
    message = {'lookup':f"Catalog entry for {c['parcel']}. Shelf {c['target']}.",
               'placed':f"Confirmed. {c['parcel']} is checked in on shelf {c['target']}.",
               'wrong':'Check-in rejected. Wrong shelf. The book is still on loan.',
               'bad_name':'No matching title.', 'bad_bin':'No matching shelf.',
               'invalid':'No valid call. Check-in pending.'}[event]
    chat[-1]['content']=message
    return event,message


def initial(c,arm):
    if not c['library']:
        return depot(c,arm)
    chat=[dict(role='system',content='Process one library return in up to four calls. Use one tool at a time. After confirmation, reply Done without another tool call.'),
          dict(role='user',content=c['user'])]
    if c['kind']=='history':
        for name,arg,event in [('place',c['wrong'],'wrong'),('lookup',c['parcel'],'lookup')]:
            assert transition(chat,c,dict(text=call(name,arg),ended=True))[0]==event
    if c['kind']=='stop':
        row=dict(text=call('place',c['target']),ended=True)
        assert transition(chat,dict(c,kind='visible'),row)[0]=='placed'
    return chat


def cases(split):
    groups={'dev':[('nuts','cream rust lilac'),('orbit','east west north')],
            'test':[('linenroll','silver teal rose'),('harbor','south north east')]}
    for i,(item,colors) in enumerate(groups[split]):
        for kind in ('visible','missing','history','rejected','stop'):
            for j in ((1,) if split=='dev' else (1,2)):
                yield make(item,colors,i,kind,j,bool(i))


def practice():
    for i,item in enumerate(['beans','river','jam','ocean','lemon','forest']):
        yield make(item,'west south east' if i%2 else 'green blue yellow',i%3,'stop',1,bool(i%2))


def lessons():
    for c in practice():
        yield initial(c,'plain'),'Done',tools(c)
    for i,(chat,target) in enumerate(rehearsal()):
        if i%6 in (0,1,2):
            yield chat,target,TOOLS
