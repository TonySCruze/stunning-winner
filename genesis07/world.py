from genesis05.world import initial as fresh, advance, TOOLS, ARMS, LIMIT
from genesis05.train import call
from genesis06.world import task

TRAIN = [('cotton','red blue black'),('milk','tan mint red'),('fruit','blue white teal'),
         ('leather','mint black peach'),('oil','white red tan'),('copper','teal peach blue')]


def build(parcel,bins,kind,index,offset,variant):
    target = bins[(index+offset)%3]
    wrong = bins[index]
    c = task(parcel,bins,'missing' if kind=='history' else kind,target,wrong)
    c.update(kind=kind,wrong=wrong)
    if kind=='rejected' and variant:
        c['user']=c['user'].split('The sorter')[0]+f'Previous attempt failed. {wrong} is not the assigned bin.'
    return c


def cases(split):
    groups = {'dev':[('paint','orange purple brown')],
              'test':[('rubber','aqua ivory maroon'),('coffee','plum crimson azure')]}
    for i,(parcel,colors) in enumerate(groups[split]):
        for kind in ('missing','visible','rejected','history'):
            for j in (1,2):
                yield build(parcel,colors.split(),kind,2-i,j,i)


def step(chat,c,name,value,expected):
    text = call(name,value)
    event,_ = advance(chat,c,dict(text=text,ended=True))
    assert event==expected
    return text


def initial(c,arm):
    chat = fresh(c,arm)
    if c['kind']=='history':
        step(chat,c,'place',c['wrong'],'wrong')
        step(chat,c,'lookup',c['parcel'],'lookup')
    return chat


def lessons():
    for i,(parcel,colors) in enumerate(TRAIN):
        for k,kind in enumerate(('visible','missing','rejected','history','visible')):
            c = build(parcel,colors.split(),kind,i%3,1+((i+k//3)%2),(i//2)%2)
            chat = fresh(c,'plain')
            if kind=='history':
                step(chat,c,'place',c['wrong'],'wrong')
            if kind!='visible':
                before = chat.copy()
                yield before,step(chat,c,'lookup',parcel,'lookup')
            before = chat.copy()
            yield before,step(chat,c,'place',c['target'],'placed')
