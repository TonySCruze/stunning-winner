from collections import Counter
from copy import deepcopy
from .runtime import validate
from .hold import allow_training


def prepare_rows(tok,job):
    if job.source=='protected':
        raise ValueError('Protected job')
    k,o,cards,state,mem,source,level,previous=deepcopy(job._start)
    if source!=job.source or (job.k,job.o,job.cards,job.mem,job.level)!=(k,o,cards,mem,level):
        raise ValueError('Job provenance mismatch')
    shadow=type(job)(k,o,cards,state,mem,source,level,previous)
    for logged in job.rows:
        replayed=shadow.step(tok,lambda _:deepcopy(logged['turn']))
        if logged!=replayed:
            raise ValueError('Experience replay mismatch')
    # Each failure family gets at most one negative unit per episode.
    counts=Counter(a['raw'] for a in job.rows if a['credit']=='failed')
    for a in job.rows:
        if a['source']!=job.source or a['task']!=job.task or a['raw']!=a['turn']['text']:
            raise ValueError('Experience provenance mismatch')
        validate(tok,a['messages'],job.task,job.source=='simulation',a['raw'])
        factor={'progress':1.,'failed':-1/max(1,counts[a['raw']]),'unverified':0.,'redundant':0.}[a['credit']]
        yield dict(messages=a['messages'],turn=a['turn'],source=job.source,credit=a['credit'],
                   weight=factor*(0.25 if job.source=='simulation' else 1.))


def path_loss(torch,choices,weight):
    """Stable complement via disjoint first-divergence events even at saturated logits."""
    prefix=0
    alternatives=[]
    for logits,target in choices:
        lp=logits.double().log_softmax(0)
        alternatives.append(prefix+torch.logsumexp(torch.cat((lp[:target],lp[target+1:])),0))
        prefix=prefix+lp[target]
    if weight>=0:
        return -prefix*weight
    return weight*torch.logsumexp(torch.stack(alternatives),0)


def training_loss(m,jobs):
    allow_training()
    from lineage.smollm import torch
    from life14.study import features
    rows=[a for job in jobs for a in prepare_rows(m.tokenizer,job)]
    for row,(args,kw,choices,*_) in zip(rows,features(m,rows),strict=True):
        result=m.layer(*args,**kw)
        h=m.model.model.norm(result[0] if isinstance(result,tuple) else result)
        yield path_loss(torch,[(m.model.lm_head.weight[opts]@h[0,pos],i) for pos,opts,i in choices],row['weight'])
