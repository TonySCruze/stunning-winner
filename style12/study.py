from .common import *
from .data import DEV,training
from autoresearch.budget import require_managed_run
from lineage.smollm import SmolLM,torch
from lineage.store import Store
import sys
require_managed_run()
root=Path(sys.argv[1]);phase=sys.argv[2]
torch.manual_seed(12);backend=SmolLM();assert digest(SOURCE)==PARENT
store=Store(root)
if phase=="dev":
    out=root/"parent-dev.json"
    if not out.exists():save(out,generation(backend,SOURCE,DEV))
    parent_labels=review(root,"parent-dev",read(out))
    for i,config in enumerate(CONFIGS):
        name="candidate-"+str(i);path=root/(name+".json")
        if not path.exists():
            work=root/name;work.mkdir(exist_ok=True)
            candidate,cost=backend.train(SOURCE,training(),config,work)
            sha=store.keep_checkpoint(candidate)
            responses=generation(backend,store.checkpoint(sha),DEV)
            save(path,dict(parent=PARENT,checkpoint=sha,config=config,cost=cost,responses=responses,peak_bytes=psutil.Process().memory_info().peak_wset))
        result=read(path);labels=review(root,name,result["responses"])
        decision=verdict(parent_labels,labels,list(parent_labels))
        save(root/(name+"-decision.json"),decision)
        if decision["accepted"]:break
else:
    assert phase=="test"
    from .sealed import TEST
    lock=read("research/LM-N12-choices.json")
    # Even a development stop preserves the final diagnostic candidate for a locked comparison.
    for name,path in (("parent",SOURCE),("candidate",store.checkpoint(lock["checkpoint"]))):
        out=root/(name+"-test.json")
        if not out.exists():save(out,generation(backend,path,TEST))
        review(root,name+"-test",read(out))
assert digest(SOURCE)==PARENT
