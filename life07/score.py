import sys
from pathlib import Path
from .choose import choose,read,save,cases,metrics


def score(root):
    locked=choose(root)
    assert read(Path('research/LIFE-07-choices.json'))==locked
    out={}
    for phase in ('dev','test'):
        tasks=list(cases(phase))
        models={}
        for k,v in locked.items():
            r=read(root/f'{phase}-{k}.json')
            assert r['parent']==v['parent'] and r['layer']==v['layer']
            models[k]=dict(**r,scores=metrics(tasks,r['turns']))
        out[phase]=dict(tasks=tasks,models=models)
    return out


def summary(data,choices):
    s={k:r['scores'] for k,r in data['test']['models'].items()}
    passed=all(s[k+'-day28']['tracking']>=max(5,s[k+'-life1']['tracking']+2)
               for k in ('willow','alder'))
    brief='LIFE-07 increased history tracking '+('supported' if passed else 'not supported')
    return dict(passed=passed,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
