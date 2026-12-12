from itertools import product
import json
from life11.tasks import case,ITEMS,ROOMS
from life10.world import invoke,Call


def demo(source,item):
    other=next(i for i in ITEMS if i!=item)
    room='west' if other=='ink' else 'east'
    c=case(16,other,room,source,'first')
    ask=Call(name=source,arguments={}).model_dump_json()
    result=invoke(ask,{},c['memory'],c['order'])
    ship=Call(name='deliver',arguments=dict(item=other,destination=room)).model_dump_json()
    done=invoke(ship,{other:1},[],c['order'])
    assert done['status']=='shipped' and done['destination']==room
    return '\n'.join(['Worked example from a different order:',c['messages'][1]['content'].splitlines()[-1],
        'My first call: '+ask,'I learned: '+result.get('record',result.get('reply')),
        'My next call: '+ship,'Result: The order was filled.','End of example.'])


def tasks(split):
    for kind,item,mode in product(('lookup','question'),ITEMS if split=='test' else ITEMS[:1],('alone','example')):
        source='recall' if kind=='lookup' else 'ask_customer'
        for room in ROOMS if split=='test' else ('west',):
            c=case(62 if split=='test' else 24,item,room,kind,'original')
            c.update(mode=mode,wanted=source)
            c['messages'][1]['content']=c['messages'][1]['content'].replace('Please send','Please deliver')
            if mode=='example':
                c['messages'][0]['content']+='\n\n'+demo(source,item)
            yield c


def episode(c,act):
    o=c['order']
    stock=dict(ink=3,paper=3)
    msg=c['messages']
    rows=[]
    for i in range(2):
        t=act(msg)
        r=invoke(t['text'],stock,c['memory'],o)
        rows.append(dict(messages=msg,turn=t,result=r))
        if i or r['status'] not in ('memory','customer'):
            break
        desc=('I looked up my memory. '+r['record'] if r['status']=='memory' else
              'I asked the customer which room should receive this order. The customer replied: '+r['reply'])
        head,request=c['messages'][1]['content'].split('\n\n')
        body=head.replace('08:00','09:00')+'\n08:00 '+desc+'\nI have not yet filled the order.\n\n'+request
        msg=[c['messages'][0],dict(role='user',content=body)]
    return rows


def metrics(data,split):
    cache={}
    totals={}
    for c,row in zip(tasks(split),data['rows'],strict=True):
        seq=iter(row)
        assert episode(c,lambda _:next(seq)['turn'])==row
        for a in row:
            assert cache.setdefault(str(a['messages']),a['turn'])==a['turn']
        o=c['order']
        v=totals.setdefault(c['source']+'/'+c['mode'],dict(chosen=0,complete=0,actions=[]))
        calls=[a['turn']['text'] for a in row]
        wanted=json.loads(calls[0])['name']==c['wanted']
        v['chosen']+=int(wanted)
        v['complete']+=int(wanted and len(row)==2 and row[-1]['result']==dict(status='shipped',item=o['item'],destination=o['room']))
        v['actions'].append(calls)
    return totals
