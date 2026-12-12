from life11.study import decide
from .tasks import tasks,episode
from .prepare import paths,save,Path,sys


def run(root,split):
    from lineage.smollm import SmolLM
    from naturalstudy.study import state_hash
    m=SmolLM()
    m.model.eval()
    for k,path in paths().items():
        m.validate(path)
        cache={}
        def act(msg):
            key=str(msg)
            if key not in cache:
                cache[key]=decide(m,msg)
                assert cache[key]['seconds']<90
            return cache[key]
        rows=[episode(c,act) for c in tasks(split)]
        save(root/f'{split}-{k}.json',dict(parent=path.name,layer=state_hash(m.layer),rows=rows))
        print(k,flush=True)


if __name__=='__main__':
    root,split=Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        score(root)
    else:
        run(root,split)
