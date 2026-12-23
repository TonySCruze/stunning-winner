from genesis09.world import make, initial, transition, tools, TOOLS, LIMIT, ARMS
from genesis06.world import lessons as rehearsal
from genesis05.train import call


def cases(split):
    groups={'dev':[('cereal','rust navy cream'),('moon','east west north')],
            'test':[('pasta','black blue red'),('sunrise','north west south')]}
    for i,(item,colors) in enumerate(groups[split]):
        for kind in ('visible','missing','history','rejected','stop'):
            for j in ((1,) if split=='dev' else (1,2)):
                yield make(item,colors,i,kind,j,bool(i))


def practice():
    for i,item in enumerate(('beans','river','jam','ocean','lemon','forest')):
        for kind in ('pending','stop'):
            yield make(item,'west south east' if i%2 else 'green blue yellow',i%3,kind if kind=='stop' else 'missing',1,bool(i%2))


def paired_chat(c):
    chat=initial(c,'plain')
    if c['kind']=='stop':
        chat=chat[:-2]
        chat[1]['content']=make(c['parcel'],' '.join(c['bins']),0,'missing',1,c['library'])['user']
    working=dict(c,kind='missing')
    def perform(name,value,event):
        result=transition(chat,working,dict(text=call(name,value),ended=True))
        if result[0]!=event:
            raise ValueError(result)
    perform('lookup',c['parcel'],'lookup')
    if c['kind']=='stop':
        perform('place',c['target'],'placed')
    return chat


def reward(c,row):
    event,msg=transition(paired_chat(c),c,row)
    return event,msg,1 if event in ('placed','done') else -1


def lessons():
    for c in practice():
        target='Done' if c['kind']=='stop' else call('place',c['target'])
        yield paired_chat(c),target,tools(c)
    for i,(chat,target) in enumerate(rehearsal()):
        if i%6 in (0,1,2):
            yield chat,target,TOOLS
