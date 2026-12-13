from pa04.prepare import *
from campus.observations import ObservationJob
from copy import deepcopy


def cases(dev=False):
    for j,kind in enumerate(['plant']*4+['stamp','stamp','team','team']):
        for swap in (False,True):
            cards=campus(2951 if dev else 2963)
            if swap:
                for c in cards:
                    if c['topic']!='plant' and c['current']:
                        parts=c['text'].split()
                        parts[-2]={'low':'high','high':'low','east':'west','west':'east'}[parts[-2]]
                        c['text']=' '.join(parts)
            o,_=fixture(cards,48 if dev else 117,kind,j%4)
            yield cards,dict(o,lead='Please' if dev else 'Kindly',item=('paper','ink')[j%2])


def scenarios(tok,k,dev=False):
    for i,(cards,o) in enumerate(cases(dev)):
        versions={}
        for cls,key in ((Job,'control'),(ObservationJob,'plain')):
            job=cls(k,o,cards,sandbox())
            for n,raw in enumerate(script(o)[:-1]):
                job.step(tok,lambda _:dict(text=raw))
                if n==0:
                    versions[key]=job.messages()
        versions['apply']=job.messages()
        yield i,cards,o,versions


if __name__=='__main__':
    save(Path(sys.argv[1])/'meta.json',locks())
