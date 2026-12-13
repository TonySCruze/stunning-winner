from genesis05.study import run
from .prepare import Path,sys,read,SEED,PARENT,meta
from .world import cases,lessons,initial,advance
from .probes import snapshot

if __name__=='__main__':
    root,split = Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        assert score(root)==read(Path('research/GENESIS-08.json'))
    else:
        assert meta()==read(root/'meta.json')
        run(root,split,case_source=cases,lesson_source=lessons,parent=PARENT,seed=SEED,start_chat=initial,batch=10,transition=advance,probe=snapshot)
