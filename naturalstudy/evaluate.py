"""Frozen conservative lexical scoring of open-ended generated responses."""
import re
from .data import TASKS,ROSTER

def parse(task,raw):
    words=re.findall(r"[a-z]+(?:'[a-z]+)?",raw.lower())
    if not words: return 'unclassified'
    if any(w in {'not','never','neither','cannot',"isn't","aren't","doesn't","don't",'unsure','uncertain','unknown'} for w in words): return 'unclassified'
    lexicon={}
    for examples in ROSTER[task].values():
        for _,answer,aliases in examples:
            for alias in aliases:
                if alias in lexicon and lexicon[alias]!=answer: raise ValueError('Ambiguous alias')
                lexicon[alias]=answer
    labels={lexicon[w] for w in words if w in lexicon}
    return next(iter(labels)) if len(labels)==1 else 'unclassified'

def accuracy(model,tokenizer,rows,memory=None,seed=0):
    from .learning import predict
    output={}
    for ti,task in enumerate(TASKS):
        examples=memory.get(task,()) if memory is not None else ()
        answers=[]
        for i,row in enumerate(rows[task]):
            raw,inputs,outputs=predict(model,tokenizer,row['prompt'],examples,seed+ti*100+i)
            answers.append(dict(number=row['number'],target=row['target'],raw=raw,
                                predicted=parse(task,raw),input_tokens=inputs,output_tokens=outputs))
        output[task]=answers
    return output

from progressive.evaluate import LANGUAGE_PROBE,language_loss
