import sys,math
from pathlib import Path
from statistics import mean
from autoresearch.runner import read,save,digest
from .study import inputs,prompts,SEEDS


def checked(root,k,split):
    log,paths=inputs(k)
    assert read(root/f'{k}.json')==dict(log=log,hashes=[p.name for p in paths])
    data=read(root/f'{k}-{split}.json')
    assert data['cases']==list(prompts(log,split=='test'))
    assert (data['parameters'],data['trainable'])==(134515008,3540096)
    assert len(data['rows'])==17
    for row in data['rows']:
        assert len(row)==len(data['cases'])
        for s in row:
            assert 0<s['east']+s['west']<=1.00000001 and s['top_p']>=max(s['east'],s['west'])
            assert math.isclose(math.log(s['east']/s['west']),s['margin'],abs_tol=.00002)
    return data


def curve(data):
    cases=data['cases']
    out=[]
    for j,row in enumerate(data['rows']):
        first=[(c,s) for c,s in zip(cases,row) if not c['retry']]
        east=[s['east'] for c,s in first if c['room']=='east']
        west=[s['west'] for c,s in first if c['room']=='west']
        out.append(dict(step=j,east=mean(east),west=mean(west),correct=(mean(east)+mean(west))/2,
                        east_top=sum(s['top']==data['east'] for c,s in first),
                        close=sum(c['room']=='east' and s['margin']>=-1 for c,s in first)))
    return out


def choose(root):
    out={}
    for k in SEEDS:
        data=checked(root,k,'dev')
        for i,c in enumerate(data['cases']):
            assert data['rows'][c['n']][i]['top']==data['west']
        out[k]=dict(curve=curve(data),digest=digest(root/f'{k}-dev.json'))
    return out


if __name__=='__main__':
    save(Path(sys.argv[2]),choose(Path(sys.argv[1])))
