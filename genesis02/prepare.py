from genesis01.prepare import Path,sys,read,save,digest,render
from collections import Counter
import re

SEED=3202
NAMES='Ada Ben Nina Omar Eva Sam Lucy Paul Nora Theo Jade Finn Rose Drew June Jack Emma Noah Ruby Mike Anna Luke Kate Mark Beth Evan Jane Pete Alice David Sarah Henry Clara Felix Rita Luis Pearl Walt Lily Ryan Oscar Grace James Mary Vera Leon Tessa Neil'.split()
WORDS='coin lamp ring shoe chair desk apple pear ball kite shell leaf fork spoon drum flute sock scarf plate bowl star moon train boat brush comb shirt coat duck swan bike car lock crown wheel drumstick cake bread door gate box jar rope stick dog cat bird fish'.split()
COLORS='red blue green yellow purple orange brown gray silver violet cyan teal'.split()
SKILLS=('instruction','present','relevance','gap','mapping')
FOUNDER=Path('research/GENESIS-01-founder.json')


def cases(split):
    start,n={'train':(0,16),'dev':(16,2),'test':(18,4)}[split]
    for j in range(n):
        g=start+j
        a,b=WORDS[2*g:2*g+2]
        u,v=NAMES[2*g:2*g+2]
        p,q=COLORS[2*(g%6):2*(g%6)+2]
        if j%4>=2:
            p,q=q,p
        novel=split=='test' and j>=2
        for skill in SKILLS+(('dated',) if split=='test' else ()):
            for i in (0,1):
                first,second=(a,b) if not i else (b,a)
                color,other=(p,q) if not i else (q,p)
                who=(u,v)[i]
                target=(a,b)[j%2]
                known=(p,q)[j%2]
                info=f'The {target} is {known}.' if i==j%2 else f'The {target} is small.'
                distract=f'The {(b,a)[j%2]} is {(q,p)[j%2]}.'
                facts=info+' '+distract if j%4<2 else distract+' '+info
                if skill=='instruction':
                    text=(f'List: {a}, {b}. Select position {i+1}.' if novel else
                          f'Words: {a}, {b}. Return the {("first","last")[i]} word.')
                    answer=first
                elif skill=='present':
                    old=(p,q)[j%2]
                    text=(f'Current color: {color}. Old color: {old}. Which color is current?' if novel else
                          f'Yesterday the {a} was {old}. Today it is {color}. What color is it today?')
                    answer=color
                elif skill=='relevance':
                    text=(f'{v} owns the {b}. {u} owns the {a}. Which object belongs to {who}?' if novel else
                          f'{u} has the {a}. {v} has the {b}. What does {who} have?')
                    answer=first
                elif skill=='gap':
                    text=facts+(f' Give the color of the {target}, or unknown if absent.' if novel else
                          f' What color is the {target}? If unspecified, say unknown.')
                    answer=known if i==j%2 else 'unknown'
                elif skill=='mapping':
                    text=(f'Code: {q} = {b}, {p} = {a}. Decode {color}.' if novel else
                          f'Rule: {p} means {a}, {q} means {b}. The signal is {color}. Which object?')
                    answer=first
                else:
                    text=f'Friday: I found a {a}. Saturday: I found a {b}. What did I find on {("Friday","Saturday")[i]}?'
                    answer=first
                yield dict(pair=f'{skill}-{g}',skill=skill,side=i,novel=novel,user=text+' Answer with one word.',answer=answer)


def marks(row):
    s=row['output'].strip().lower()
    answer=row['case']['answer']
    fmt=bool(re.fullmatch('[a-z]+',s))
    # Only explicit positive forms, with no second answer or ambiguous continuation.
    prefix=r'(?:(?:the )?(?:first word|last word|word|answer|color|object|signal|[a-z]+) is |(?:[a-z]+) (?:has|owns) |i found |it is )?'
    if s.startswith(('not ','never ','no ')):
        return False,False
    if row['case']['skill']=='relevance':
        target=re.search(r'(?:does |to )([A-Z][a-z]+)',row['case']['user'])[1].lower()
        prefix=r'(?:(?:the answer|the object|it) is |'+target+r' (?:has|owns) )?'
    meaning=bool(re.fullmatch(prefix+r'(?:(?:a|an|the) )?["\x27]?'+re.escape(answer)+r'["\x27]?[.!]?',s))
    return meaning and not row['limit'],fmt and not row['limit']


def validate():
    train,dev,test=[list(cases(k)) for k in ('train','dev','test')]
    assert len(set(x['user'] for x in train+dev+test))==len(train+dev+test)
    refs=read(Path('research/GENESIS-02-prompts.json'))['families']
    for x in train+dev:
        ref=refs[x['pair']+'-'+str(x['side'])]
        assert ref['user']==x['user'] and ref['reference_response']==x['answer']
    assert Counter(x['skill'] for x in train)==Counter({s:32 for s in SKILLS})
    return dict(founder=digest(FOUNDER),seed=SEED,count=len(train))


if __name__=='__main__':
    save(Path(sys.argv[1])/'meta.json',validate())
