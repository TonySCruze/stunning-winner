from time import monotonic
import json,sys
from pathlib import Path
from .prepare import paths,save
from .tasks import cases

from life10.world import language


def branches(paths,prefix):
    return sorted({p[len(prefix)] for p in paths if p[:len(prefix)]==prefix and len(p)>len(prefix)})


def decide(m,msg):
    from lineage.smollm import torch
    start=monotonic()
    tok=m.tokenizer
    paths=[tok.encode(s,add_special_tokens=False) for s in language()]
    x=tok.apply_chat_template(msg,add_generation_prompt=True)
    ids=[]
    masks=[]
    compute=0
    with torch.inference_mode():
        while allowed:=branches(paths,ids):
            if len(allowed)==1:
                ids.append(allowed[0])
                continue
            y=torch.tensor([x+ids])
            compute+=y.numel()
            hidden=m.model.model(input_ids=y,use_cache=False).last_hidden_state
            logits=m.model.lm_head(hidden[0,-1])
            probs=logits.softmax(0)
            if not masks:
                tokens={json.loads(raw)['name']:path[len(ids)] for raw,path in zip(language(),paths)}
                assert len(set(tokens.values()))==len(allowed)==4
                tool_probs={k:float(probs[i]/probs[allowed].sum()) for k,i in tokens.items()}
            chosen=allowed[int(logits[allowed].argmax())]
            masks.append(dict(position=len(ids),allowed=allowed,chosen=chosen,top=int(logits.argmax()),
                              mass=float(probs[allowed].sum()),prob=float(probs[chosen])))
            ids.append(chosen)
    text=tok.decode(ids)
    assert text in language() and masks
    return dict(tool_probs=tool_probs,text=text,ids=ids,input_tokens=len(x),generated_tokens=len(ids),compute=compute,
                masks=masks,forced=len(ids)-len(masks),prefix='',seconds=monotonic()-start)



def run(root,split):
    from lineage.smollm import SmolLM
    from naturalstudy.study import state_hash
    m=SmolLM()
    m.model.eval()
    tasks=list(cases(split))
    for k,path in paths().items():
        m.validate(path)
        turns=[]
        for c in tasks:
            t=decide(m,c['messages'])
            assert t['seconds']<90
            turns.append(t)
        save(root/f'{split}-{k}.json',dict(parent=path.name,layer=state_hash(m.layer),tasks=tasks,turns=turns))
        print(k,flush=True)


if __name__=='__main__':
    root,split=Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        score(root)
    else:
        run(root,split)
