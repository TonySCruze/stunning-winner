from genesis05.world import initial, advance, TOOLS, ARMS, LIMIT
from genesis05.train import call

TRAIN = [('paper','red blue white'),('sugar','black tan mint'),('flour','blue peach red'),
         ('honey','white tan black'),('coal','teal mint blue'),('glass','peach red tan'),
         ('wood','mint white teal'),('chalk','black blue peach')]


def task(parcel,bins,kind,target,wrong):
    note = {'missing':'The assignment label is blank.',
            'visible':f'The label assigns it to {target}.',
            'rejected':f'The sorter rejected {wrong} as the wrong bin. The parcel is still here.'}[kind]
    a,b,c = bins
    return dict(parcel=parcel,bins=bins,kind=kind,target=target,
                user=f'Sort the {parcel} parcel. The only bins are {a}, {b} and {c}. {note}')


def cases(split):
    groups = {'dev':[('ink','yellow violet green')],
              'test':[('linen','amber coral olive'),('sand','ruby silver bronze')]}
    for i,(parcel,colors) in enumerate(groups[split]):
        bins = colors.split()
        for kind in ('missing','visible','rejected'):
            for j in (1,2):
                yield task(parcel,bins,kind,bins[(i+j)%3],bins[i])


def lessons():
    for i,(parcel,colors) in enumerate(TRAIN):
        bins = colors.split()
        for j,kind in enumerate(('visible','missing','visible','rejected')):
            target,wrong = bins[(i+j)%3],bins[(i+j+1)%3]
            history = j==3 and i%2==0
            case = task(parcel,bins,'missing' if history else kind,target,wrong)
            chat = initial(case,'plain')
            if history:
                event,_ = advance(chat,case,dict(text=call('place',wrong),ended=True))
                assert event=='wrong'
            if kind!='visible':
                lookup = call('lookup',parcel)
                yield chat.copy(),lookup
                assert advance(chat,case,dict(text=lookup,ended=True))[0]=='lookup'
            place = call('place',target)
            yield chat.copy(),place
            assert advance(chat,case,dict(text=place,ended=True))[0]=='placed'
