from .choose import *


def score(root):
    lock=choose(root)
    assert lock==read(Path('research/GENESIS-02-choices.json'))
    result=dict(epochs=[read(root/f'epoch{e}.json') for e in (1,2)])
    for arm in ('parent','branch'):
        r=read(root/f'{arm}.json')
        assert r['layer']==lock['base' if arm=='parent' else 'layer']
        result[arm]=dict(**r,metrics=measure(r['rows'],'test'))
    return result


def summary(data,choices):
    a,b=[data[k]['metrics'] for k in ('parent','branch')]
    ok=(b['total']['pairs']>=a['total']['pairs']+4 and b['total']['format']>=36
        and min(b['skills'][s]['pairs'] for s in SKILLS)>=2 and b['skills']['dated']['pairs']>=a['skills']['dated']['pairs'])
    brief='GENESIS-02 foundational prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
