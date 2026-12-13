from .choose import sys,Path,read,save,choose,results


def score(root):
    locks=choose(root)
    assert locks==read(Path('research/LIFE-13-choices.json'))
    out={}
    for k in locks:
        fit=read(root/k/'fit.json')
        out[k]=dict(fit=fit,test=results(root,k,'test',fit),
                    logs={f'{s}-{a}':read(root/k/f'{s}-{a}.json') for s in ('dev','test') for a in ('parent','trained')})
    return out


def summary(data,choices):
    def passed(h):
        a,b=[h['test'][arm]['scores'] for arm in ('parent','trained')]
        return (all(b[k]['clean']>=6 and b[k]['clean']>a[k]['clean'] for k in ('team','stamp'))
                and all(b[k]['clean']>=max(3,a[k]['clean']) for k in ('direct','dated')))
    ok=all(passed(h) for h in data.values())
    brief='LIFE-13 independent library prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
