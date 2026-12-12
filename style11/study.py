from .config import *
from .data import DEV
import sys,time,psutil
from autoresearch.budget import require_managed_run
from lineage.smollm import SmolLM,torch
from lineage.scoring import validate_response_mode
require_managed_run()
root=Path(sys.argv[1]); phase=sys.argv[2]
if phase == "test":
    from .sealed import TEST
    rows=TEST
else:
    assert phase == "dev"
    rows=DEV
assert digest(SOURCE)==PARENT
out=root/(phase+".json")
if not out.exists():
    torch.manual_seed(11)
    backend=SmolLM(); backend.validate(SOURCE); backend.model.eval()
    runs={}
    with torch.inference_mode():
        for row in rows:
            for arm in ("current","guided"):
                q=row["question"]+("\n\nResponse guidance: "+GUIDANCE if arm=="guided" else "")
                validate_response_mode(dict(question=q))
                started=time.perf_counter()
                ids=backend.tokenizer.apply_chat_template([dict(role="user",content=q)],add_generation_prompt=True,return_tensors="pt")
                assert ids.numel()<=512
                output=backend.model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),do_sample=False,max_new_tokens=160)[0,ids.numel():]
                runs[row["id"]+"-"+arm]=dict(task=row,arm=arm,question=q,assembled=backend.tokenizer.decode(ids[0]),text=backend.tokenizer.decode(output,skip_special_tokens=True),input_tokens=ids.numel(),generated_tokens=len(output),capped=output[-1].item()!=backend.model.generation_config.eos_token_id,seconds=time.perf_counter()-started)
    assert digest(SOURCE)==PARENT
    save(out,dict(checkpoint=PARENT,parameters=backend.parameters,updates=0,runs=runs,peak_bytes=psutil.Process().memory_info().peak_wset))
print("Responses saved; awaiting recorded rubric review",flush=True)
review=root/(phase+"-review.json")
while not review.exists():
    time.sleep(1)
labels=read(review); result=read(out)
assert set(labels)==set(result["runs"])
for k,v in labels.items():
    assert type(v["content"]) is bool and type(v["presentation"]) is int and 0<=v["presentation"]<=2 and v["reason"]
print("Review complete",flush=True)
