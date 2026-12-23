from genesis18.world import Job,FIELDS,VALUES,NAMES,PRACTICE,HOLDOUT
from genesis14.world import make

def jobs():
    for w in (*PRACTICE,HOLDOUT):
        for i in (range(26,30) if w==HOLDOUT else (26,)):
            fs=FIELDS[w]
            values={f:VALUES[f][(i+i//4)%4] for f in fs}
            missing=fs[i%2] if i%5 in (1,4) else None
            given=(fs[0],) if i%3==0 and missing!=fs[0] else ()
            saved=(fs[0],) if i%4==0 and missing!=fs[0] else ()
            if saved and fs[0] not in given:
                given=(fs[0],)
            yield Job(w,NAMES[i],values,missing,given,saved)

def anchors():
    items=("compass","kettle","marble","violin","envelope","ribbon")
    bins=("coral","indigo","beige")
    scenarios=("bad_inspect","bad_guide","bad_place","missing_place","bad_bin","confirmed")
    return [make(items[i],bins,0,i,sc,True) for i,sc in enumerate(scenarios)]
