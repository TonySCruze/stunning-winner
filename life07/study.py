from pathlib import Path
import sys,time
from autoresearch.runner import read,save
from life06.study import batch
from .prepare import paths
from .tasks import cases


def run(root,split):
    from lineage.smollm import SmolLM,torch
    from naturalstudy.study import state_hash
    m=SmolLM()
    m.model.eval()
    tasks=list(cases(split))
    for k,path in paths().items():
        file=root/f'{split}-{k}.json'
        if file.exists():
            continue
        m.validate(path)
        turns=[]
        seconds=0
        for start in range(0,len(tasks),5):
            group=tasks[start:start+5]
            result,duration=batch(m,group)
            turns.extend(result)
            seconds+=duration
        # Separately measure full-vocabulary destination probabilities.
        begin=time.monotonic()
        with torch.inference_mode():
            for c,t in zip(tasks,turns):
                x=m.tokenizer.apply_chat_template(c['messages'],add_generation_prompt=True)
                stem='Send '+c['item']+' to'
                prefix=m.tokenizer.encode(stem,add_special_tokens=False)
                assert len(x)==t['input_tokens']
                y=torch.tensor([x+prefix])
                logits=m.model.lm_head(m.model.model(input_ids=y,use_cache=False).last_hidden_state[0,-1])
                p=logits.double().softmax(0)
                t['diagnostic']=dict(stem=stem,tokens=len(x)+len(prefix))
                for room in ('east','west'):
                    ids=m.tokenizer.encode(stem+' '+room,add_special_tokens=False)
                    assert ids[:-1]==prefix
                    t['diagnostic'][room]=p[ids[-1]].item()
        save(file,dict(parent=path.name,layer=state_hash(m.layer),fixed=m.fixed,turns=turns,
                       seconds=seconds,diagnostic_seconds=time.monotonic()-begin))
        print(k,flush=True)


if __name__=='__main__':
    root,split=Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        score(root)
    else:
        run(root,split)
