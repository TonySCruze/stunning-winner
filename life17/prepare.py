from life16.prepare import Path,sys,read,save,Store,prior,digest
from life16.practice import training
from life16.retry_credit import retry_credit

archive=Path('research/LIFE-16.json')
old=Store(Path('runs/LIFE-16/alder'))
arms=('original','corrected','split')


def inputs():
    h=read(archive)['alder']
    f=next(r for r in h['fits'] if r['day']==62 and r['arm']=='light')
    sim=h['practice'][1]
    awake,dream=training(prior('alder')+h['log'][:2],sim,'alder')
    first,retry=sim['attempts']
    signs=[a['success'] for a in dream]
    fixed=signs[:len(first['rows'])]+[a['success'] for a in retry_credit(first,retry)]
    assert signs==[True,False,False,False,True] and fixed==[True,False,False,True,True]
    assert all(a.get('success',True) for a in awake)
    return h,f,awake,dream,fixed


def meta():
    _,f,a,b,c=inputs()
    return dict(source=digest(archive),parent=old.checkpoint(f['parent']).name,
                original=old.checkpoint(f['sha']).name,awake=len(a),fixed=c)


if __name__=='__main__':
    save(Path(sys.argv[1])/'meta.json',meta())
