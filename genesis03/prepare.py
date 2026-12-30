from genesis02.prepare import Path,sys,read,save,digest,render,FOUNDER,SKILLS,SEED,marks
from genesis02.prepare import cases as old
import hashlib
import re

ROOT=Path('runs/GENESIS-02')
ARMS=('single','varied','deep','both')

def founder_digest(content):
    # GENESIS-02 pinned the Windows checkout bytes; normalize checkout newlines.
    canonical=content.replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')
    return hashlib.sha256(canonical).hexdigest()


def training(varied):
    for c in old('train'):
        g=int(c['pair'].split('-')[1])
        if not varied or g%4==0:
            yield c
            continue
        text=c['user'].removesuffix(' Answer with one word.')
        j=g%4-1
        if c['skill']=='instruction':
            text=text.replace('Words:',('Terms:','Items:','Pair:')[j]).replace('Return',('Give','Select','Write')[j])
        elif c['skill']=='present':
            text=text.replace('Yesterday','Earlier').replace('Today',('Now','Currently','At present')[j]).replace('today','now')
        elif c['skill']=='relevance':
            text=text.replace(' has ',(' holds ',' carries ',' keeps ')[j]).replace(' have?',(' hold?',' carry?',' keep?')[j])
        elif c['skill']=='gap':
            text=text.replace('What color is','Give the color of').replace('If unspecified, say unknown.',('Say unknown if missing.','Use unknown if not given.','If the color is missing, reply unknown.')[j])
        else:
            text=text.replace('means',('stands for','represents','points to')[j]).replace('Which object?', 'Name the corresponding object.')
        yield dict(c,user=text+' Answer with one word.')


def probes():
    groups=[('tray','basket','Ruth','Andy','red','blue'),('milk','cheese','Carl','Maya','green','yellow'),
            ('rock','leaflet','Gina','Ivan','brown','gray'),('bell','pencil','Joel','Amy','purple','orange')]
    for j,(a,b,u,v,p,q) in enumerate(groups):
        for skill in SKILLS:
            for novel in (False,True):
                for i in (0,1):
                    obj=(a,b)[i]
                    col=(p,q)[i]
                    who=(u,v)[i]
                    pos=('first','last')[i]
                    old_color=(p,q)[j%2]
                    target=(a,b)[j%2]
                    known=(p,q)[j%2]
                    info=f'The {target} is '+(known if i==j%2 else 'small')+'.'
                    extra=f'The {(b,a)[j%2]} is {(q,p)[j%2]}.'
                    facts=info+' '+extra if j<2 else extra+' '+info
                    if skill=='instruction':
                        s=f'Choose the {pos} entry from this list: {a}, {b}.' if novel else f'Words: {a}, {b}. Return the {pos} word.'
                        answer=obj
                    elif skill=='present':
                        s=f'Previously the {a} was {old_color}. Its current color is {col}. Which color is current?' if novel else f'Yesterday the {a} was {old_color}. Today it is {col}. What color is it today?'
                        answer=col
                    elif skill=='relevance':
                        s=f'{u} owns the {a}. {v} owns the {b}. What belongs to {who}?' if novel else f'{u} has the {a}. {v} has the {b}. What does {who} have?'
                        answer=obj
                    elif skill=='gap':
                        s=facts+(f' Which color describes the {target}? Write unknown if no color is stated.' if novel else f' What color is the {target}? If unspecified, say unknown.')
                        answer=known if i==j%2 else 'unknown'
                    else:
                        s=f'Use this code: {p} maps to {a}, {q} maps to {b}. What does {col} map to?' if novel else f'Rule: {p} means {a}, {q} means {b}. The signal is {col}. Which object?'
                        answer=obj
                    yield dict(user=s+' Answer with one word.',answer=answer,skill=skill,novel=novel,side=i,group=j)


def meta():
    lock=read(Path('research/GENESIS-02-choices.json'))
    assert founder_digest(FOUNDER.read_bytes())==lock['parent'] and digest(ROOT/lock['file'])==lock['sha']
    refs=read(Path('research/GENESIS-03-prompts.json'))['families']
    for v in (0,1):
        for i,c in enumerate(training(v)):
            f=refs[f'{v}-{i}']
            assert (f['user'],f['reference_response'])==(c['user'],c['answer'])
    return dict(parent=lock['parent'],archived=lock['sha'],seed=SEED)


if __name__=='__main__':
    save(Path(sys.argv[1])/'meta.json',meta())
