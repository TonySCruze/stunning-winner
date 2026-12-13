from .choose import *


def score(root):
    lock=choose(root)
    assert lock==read(Path('research/GENESIS-01-choices.json'))
    assert lock['founder']==read(Path('research/GENESIS-01-founder.json'))
    result={}
    for arm,(name,fmt) in ARMS.items():
        test=read(root/f'test-{arm}.json')
        dev=read(root/f'dev-{arm}.json')
        assert test['files']==dev['files'] and test['parameters']==dev['parameters'] and test['format']==fmt
        result[arm]=dict(dev=dev,test=test,score=analyze(test['rows'],'test'))
    return result


def summary(data,choices):
    arm=choices['founder']['arm']
    s=data[arm]['score']
    ok=s['pairs']>=12 and min(s['skills'].values())>=1
    brief=f"GENESIS-01 {arm} {s['pairs']}/16 pairs, readiness {ok}"
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
