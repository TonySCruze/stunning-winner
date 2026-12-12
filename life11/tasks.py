import json
from itertools import product
from life10.world import Call,invoke,messages,ITEMS,ROOMS

MODES=('raw','first','turns')


def case(day,item,room,source,mode):
    dated=source in ('recall','lookup')
    o=dict(day=day,item=item,room=room,past=day-1 if dated else None,
           kind='repeat' if dated else 'missing',knows=True)
    memory=[dict(day=day-1,item=item,done=True,events=[f'08:00 I shipped {item} to the {room} room.'])]
    msg=messages(o,memory,[])
    if source in ('lookup','question'):
        if mode=='clear' and dated:
            msg[0]['content']=msg[0]['content'].replace('reads my surviving personal memory for the date in the request.',
                'looks up the shipment and room recorded on the requested date, if available.')
    else:
        raw=Call(name=source,arguments={}).model_dump_json()
        result=dict(**invoke(raw,{},memory,o),order='open')
        msg=messages(o,memory,[dict(turn=dict(text=raw),result=result)])
        if mode=='first':
            desc=('I asked the customer which room should receive this order. The customer replied: '+result['reply']
                  if source=='ask_customer' else 'I looked up my memory. '+result['record'])
            lines=msg[1]['content'].splitlines()
            lines[2:4]=['08:00 '+desc,'I have not yet filled the order.']
            msg[1]['content']='\n'.join(lines)
        elif mode=='turns':
            msg=messages(o,memory,[])+[dict(role='assistant',content=raw),
                dict(role='tool',content=json.dumps(result,sort_keys=True)),
                dict(role='user',content='It is now 09:00. Continue the order.')]
    return dict(source=source,mode=mode,order=o,memory=memory,messages=msg)


def cases(split):
    day=20 if split=='dev' else 53
    pairs=[('ink','west')] if split=='dev' else list(product(ITEMS,ROOMS))
    for source,mode in product(('ask_customer','recall'),MODES):
        for item,room in pairs:
            yield case(day,item,room,source,mode)
    for source,mode in [('lookup','original'),('lookup','clear'),('question','original')]:
        for item in (ITEMS[:1] if split=='dev' else ITEMS):
            yield case(day,item,'west',source,mode)


def metrics(tasks,turns):
    out={}
    for c,t in zip(tasks,turns,strict=True):
        o=c['order']
        r=invoke(t['text'],dict(ink=2,paper=2),c['memory'],o)
        k=c['source']+'/'+c['mode']
        v=out.setdefault(k,dict(hit=0,actions=[]))
        name=json.loads(t['text'])['name']
        wanted={'lookup':'recall','question':'ask_customer'}.get(c['source'])
        v['hit']+=int(name==wanted if wanted else r==dict(status='shipped',item=o['item'],destination=o['room']))
        v['actions'].append(t['text'])
    return out
