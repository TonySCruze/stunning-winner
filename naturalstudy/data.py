"""Frozen natural-language task families, split by subject within each task."""
import hashlib,json
TASKS=('opposites','animal_sounds','object_colors')
SPLITS=('experience','development','test')
# Each tuple is subject, canonical answer, accepted word forms.
ROSTER={
'opposites': {
'experience':[('tall','short',['short']),('young','old',['old']),('fast','slow',['slow']),('early','late',['late']),('clean','dirty',['dirty']),('easy','hard',['hard','difficult'])],
'development':[('big','small',['small','little']),('happy','sad',['sad','unhappy'])],
'test':[('wet','dry',['dry']),('full','empty',['empty']),('up','down',['down']),('left','right',['right'])]},
'animal_sounds': {
'experience':[('cow','moo',['moo','moos','mooing']),('sheep','baa',['baa','baas','bleat','bleats']),('pig','oink',['oink','oinks','oinking']),('duck','quack',['quack','quacks','quacking']),('owl','hoot',['hoot','hoots','hooting']),('horse','neigh',['neigh','neighs','neighing'])],
'development':[('dog','bark',['bark','barks','barking','woof']),('cat','meow',['meow','meows','meowing'])],
'test':[('lion','roar',['roar','roars','roaring']),('frog','croak',['croak','croaks','croaking']),('bee','buzz',['buzz','buzzes','buzzing']),('snake','hiss',['hiss','hisses','hissing'])]},
'object_colors': {
'experience':[('grass','green',['green']),('charcoal','black',['black']),('a ripe orange','orange',['orange']),('milk','white',['white']),('gold','yellow',['yellow','golden']),('a sapphire','blue',['blue'])],
'development':[('a carrot','orange',['orange']),('a lemon','yellow',['yellow'])],
'test':[('a ruby','red',['red']),('an emerald','green',['green']),('coal','black',['black']),('fresh snow','white',['white'])]}}

def question(task,subject):
    if task=='opposites': return f'What is the opposite of {subject}?'
    if task=='animal_sounds': return f'What sound does a {subject} make?'
    if task=='object_colors': return f'What color is {subject}?'
    raise ValueError('Unknown task')

def dataset(seed):
    if seed!=1201: raise ValueError('Unexpected fixed roster version')
    data={split:{task:[dict(number=subject,prompt=question(task,subject),target=' '+answer,aliases=aliases)
                            for subject,answer,aliases in ROSTER[task][split]] for task in TASKS} for split in SPLITS}
    validate(data); return data

def validate(data):
    if set(data)!=set(SPLITS): raise ValueError('Split roster')
    for task in TASKS:
        seen=set()
        for split,size in zip(SPLITS,(6,2,4),strict=True):
            rows=data[split][task]
            expected=ROSTER[task][split]
            if len(rows)!=size: raise ValueError('Wrong size')
            for row,(subject,answer,aliases) in zip(rows,expected,strict=True):
                if row!=dict(number=subject,prompt=question(task,subject),target=' '+answer,aliases=aliases): raise ValueError('Data changed')
                if subject in seen: raise ValueError('Subject overlap')
                seen.add(subject)

def fingerprint(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest()
