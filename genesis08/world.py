from genesis07.world import build, step, ARMS, TOOLS, LIMIT
from genesis05.world import initial as fresh, advance as apply

TRAIN = [('oats','blue red tan'),('linencloth','mint black teal'),('wheat','white tan red'),
         ('soda','red peach mint'),('cocoa','blue white teal'),('juice','tan blue black')]


def initial(c,arm):
    chat = fresh(c,arm)
    chat[0]['content'] += ' After confirmation, reply Done without another tool call.'
    if c['kind']=='history':
        step(chat,c,'place',c['wrong'],'wrong')
        step(chat,c,'lookup',c['parcel'],'lookup')
    if c['kind']=='stop':
        step(chat,c,'place',c['target'],'placed')
    return chat


def advance(chat,c,row):
    if c['kind']=='stop':
        ok = row['ended'] and row['text'].strip().lower().rstrip('.!')=='done'
        return ('done' if ok else 'extra'), 'Already complete. No further actions executed.'
    return apply(chat,c,row)


def cases(split):
    groups = {'dev':[('pens','amber green gray')],
              'test':[('cork','scarlet bronze violet'),('syrup','pearl jade copper')]}
    for i,(parcel,colors) in enumerate(groups[split]):
        for kind in ('missing','visible','rejected','history','stop'):
            for j in (1,2):
                c = build(parcel,colors.split(),'visible' if kind=='stop' else kind,i,j,i)
                c['kind']=kind
                yield c


def lessons():
    for i,(parcel,colors) in enumerate(TRAIN):
        for kind in ('visible','missing','rejected','history'):
            c = build(parcel,colors.split(),kind,i%3,1+i%2,(i//2)%2)
            chat = initial(c,'plain')
            if kind=='history':
                # Teach both steps starting immediately after the failed action.
                chat = chat[:-2]
            if kind!='visible':
                yield chat.copy(),step(chat,c,'lookup',parcel,'lookup')
            yield chat.copy(),step(chat,c,'place',c['target'],'placed')
            if kind=='visible':
                yield chat.copy(),'Done'
