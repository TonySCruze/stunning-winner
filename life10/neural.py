from time import monotonic
from lineage.store import Store
from life03.study import objective
from .world import language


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
            chosen=allowed[int(logits[allowed].argmax())]
            masks.append(dict(position=len(ids),allowed=allowed,chosen=chosen,top=int(logits.argmax()),
                              mass=float(probs[allowed].sum()),prob=float(probs[chosen])))
            ids.append(chosen)
    text=tok.decode(ids)
    assert text in language() and masks
    return dict(text=text,ids=ids,input_tokens=len(x),generated_tokens=len(ids),compute=compute,
                masks=masks,forced=len(ids)-len(masks),prefix='',seconds=monotonic()-start)


def train(m,row,folder):
    from lineage.smollm import torch
    start=monotonic()
    m.layer.requires_grad_(True)
    trace=[]
    try:
        opt=torch.optim.AdamW(m.layer.parameters(),lr=.00003,weight_decay=0)
        opt.zero_grad()
        for a in row['attempts']:
            x=m.tokenizer.apply_chat_template(a['messages'],add_generation_prompt=True)
            turn=a['turn']
            ids=torch.tensor([x+turn['ids']])
            assert ids.numel()<=1024
            hidden=m.model.model(input_ids=ids[:,:-1],use_cache=False).last_hidden_state
            logits=m.model.lm_head(hidden[0,[len(x)+s['position']-1 for s in turn['masks']]])
            logp=sum(v[s['allowed']].log_softmax(0)[s['allowed'].index(s['chosen'])]
                     for v,s in zip(logits,turn['masks'])).double()
            # An information call shares credit for subsequent same-day completion.
            success=row['attempts'][-1]['done'] if a['result']['status'] in ('inventory','memory','customer') else a['done']
            loss=objective(torch,logp,success)
            (loss/len(row['attempts'])).backward()
            trace.append(dict(tokens=ids.numel(),success=success,logp=logp.item(),loss=loss.item()))
        norm=torch.nn.utils.clip_grad_norm_(m.layer.parameters(),1,error_if_nonfinite=True)
        opt.step()
        out=folder/'daily.pt'
        m._save(out)
        return dict(exposures=trace,seconds=monotonic()-start,norm=norm.item(),sha=Store(folder).keep_checkpoint(out))
    finally:
        m.layer.requires_grad_(False)
