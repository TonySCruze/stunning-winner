from genesis05.study import run
from .prepare import Path,sys,read,SEED,PARENT,meta
from .world import cases,lessons,initial,transition,tools
from .train import fit
from genesis08.probes import snapshot

if __name__=='__main__':
    root,split = Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        assert score(root)==read(Path('research/GENESIS-09.json'))
    else:
        assert meta()==read(root/'meta.json')
        run(root,split,case_source=cases,lesson_source=lessons,parent=PARENT,seed=SEED,start_chat=initial,batch=2,transition=transition,trainer=fit,schemas=tools,probe=snapshot)
