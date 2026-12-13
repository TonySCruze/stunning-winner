from pa03.prepare import meta,Path,sys,read,save,Store,SEEDS,ROOT,wrong,fixture,sandbox,intended,campus,json
from life14.library import COLORS,PLANTS,LEVELS,ROOMS,catalog
from campus.runtime import Job
from itertools import product
from autoresearch.runner import digest


def locks():
    current=meta()
    return {k:dict(day72=current[k],day68=read(ROOT/k/'fit69.json')['parent'],
                   active=digest(ROOT/k/'active.json')) for k in current}


def curriculum():
    from life14.world import order
    for i,j,b in product(range(4),range(4),range(2)):
        tags=list(COLORS)
        tags[i],tags[j]=tags[j],tags[i]
        levels=[LEVELS[(n-j+b)%2] for n in range(4)]
        cards=catalog(ROOMS*2,tags,levels,ROOMS[::-1]*2)
        yield cards,order(cards,45,'plant',i)
    for kind,i,item,b in product(('team','stamp'),range(4),('ink','paper'),range(2)):
        rooms=[ROOMS[(n-i+b)%2] for n in range(4)]
        cards=catalog(rooms,COLORS,LEVELS*2,rooms)
        yield cards,order(cards,46,kind,i,item)


def script(o):
    return [wrong(o)]+[intended(o,i) for i in range(3 if o['kind']=='plant' else 2)]


def examples(tok):
    for cards,o in curriculum():
        job=Job('willow',o,cards,sandbox(),source='foundation')
        for raw in script(o):
            job.step(tok,lambda _:dict(text=raw))
        yield job


def probes():
    cards=campus(2843)
    for j,kind in enumerate(['plant']*4+['stamp','stamp','team','team']):
        o,_=fixture(cards,113,kind,j%4)
        yield cards,dict(o,lead='Kindly')


if __name__=='__main__':
    save(Path(sys.argv[1])/'meta.json',locks())
