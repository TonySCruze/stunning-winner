from pathlib import Path
import sys
from autoresearch.runner import read,save,digest

PINS={
'135M':('93efa2f097d58c2a74874c7e644dbc9b0cee75a2','80521b40281d6ce74e35c9282c22539e75aa0ac8578892b2a59955ef78d55da1'),
'135M-Instruct':('12fd25f77366fa6b3b4b768ec3050bf629380bac','5af571cbf074e6d21a03528d2330792e532ca608f24ac70a143f6b369968ab8c'),
'360M':('f8027fd0eaeea54caa13c31d31b9fdc459c38b49','7aaff6661428bed033abba9522bec81938678642cca3181fe752b6ca9e1e540f'),
'360M-Instruct':('a10cc1512eabd3dde888204e902eca88bddb4951','e6bffe7435d7ddc10fd3b9a9efd429dafbacb1cb17015fb5562664e7532bf86e')}
ARMS={name+'-'+fmt:(name,fmt) for name in PINS for fmt in (('plain','chat') if name.endswith('Instruct') else ('plain',))}


def folder(name):
    return Path('models')/('SmolLM2-'+name)


def files():
    out={}
    for name,(revision,sha) in PINS.items():
        p=folder(name)
        hashes={f.name:digest(f) for f in sorted(p.iterdir()) if f.is_file() and f.suffix in ('.json','.txt','.safetensors')}
        if hashes['model.safetensors']!=sha:
            raise ValueError('Unverified stock model')
        out[name]=dict(repo='HuggingFaceTB/'+p.name,revision=revision,hashes=hashes)
    return out


def cases(split):
    groups=[('red','blue','Mia','Leo','cup','book','north','south'),
            ('gold','pink','Zoe','Max','hat','bag','east','west'),
            ('black','white','Ivy','Tom','pen','key','left','right')]
    for g in ([0] if split=='dev' else [1,2]):
        a,b,u,v,x,y,l,r=groups[g]
        first,second,one,two=[('directory','map','name','location'),('clock','scale','time','weight'),('calendar','ruler','date','length')][g]
        for i in (0,1):
            p,q=(b,a) if i else (a,b)
            z,w=(r,l) if i else (l,r)
            items=[
                ('instruction',f"Words: {x}, {y}. Return the {('last' if i else 'first')} word.",y if i else x),
                ('present',f"Yesterday the {x} was {q}. Today it is {p}. What color is it today?",p),
                ('relevance',f"{u} has the {x}. {v} has the {y}. What does {v if i else u} have?",y if i else x),
                ('gap',f"The {x} is {a}. The {y} is small. What color is the {y if i else x}? If unspecified, say unknown.",'unknown' if i else a),
                ('tool',f"The {first} shows the {one}. The {second} shows the {two}. Which tool shows the {one if i else two}?",first if i else second),
                ('apply',f"Rule: {a} means {l}, {b} means {r}. The signal is {p}. Which direction?",z),
                ('retry',f"Only {l} and {r} are possible. Exactly one works. {w.capitalize()} failed. Which should you try?",z),
                ('recall',f"Monday: I found a {x}. Tuesday: I found a {y}. What did I find on {('Tuesday' if i else 'Monday')}?",y if i else x)]
            for skill,text,answer in items:
                yield dict(pair=f'{g}-{skill}',side=i,skill=skill,user=text+' Answer with one word.',answer=answer)


def render(tok,fmt,user):
    if fmt=='plain':
        return 'Question: '+user+'\nAnswer:'
    return tok.apply_chat_template([dict(role='user',content=user)],tokenize=False,add_generation_prompt=True)


def check_review():
    refs=read(Path('research/GENESIS-01-prompts.json'))['families']
    for c in cases('dev'):
        ref=refs[c['pair']+str(c['side'])]
        assert ref['user']==c['user'] and ref['reference_response']==c['answer']


if __name__=='__main__':
    check_review()
    save(Path(sys.argv[1])/'files.json',files())
