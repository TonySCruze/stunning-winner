from life14.study import monotonic,Random,Store,objective
from .campus import SEEDS


def fit(m,bank,folder,k,day):
    from lineage.smollm import torch
    start=monotonic()
    m.layer.requires_grad_(True)
    rng=Random(SEEDS[k]+day)
    epochs=10 if day==56 else 3
    opt=torch.optim.AdamW(m.layer.parameters(),lr=0.00012 if day==56 else 0.000035,weight_decay=0)
    losses=[]
    try:
        order=list(range(len(bank)))
        for epoch in range(epochs):
            rng.shuffle(order)
            size=12 if day==56 else len(order)
            for b in range(0,len(order),size):
                batch=order[b:b+size]
                opt.zero_grad()
                total=0
                for j in batch:
                    args,kwargs,choices,n,ref,success=bank[j]
                    out=m.layer(*args,**kwargs)
                    h=m.model.model.norm(out[0] if isinstance(out,tuple) else out)
                    if epoch==0 and b==0 and day==56 and k=='willow':
                        assert torch.allclose(h,ref,atol=1e-5)
                    loss=0
                    for pos,allowed,target in choices:
                        logits=m.model.lm_head.weight[allowed]@h[0,pos]
                        loss=loss-logits.log_softmax(0)[target]
                    loss=objective(torch,-loss.double(),success)
                    (loss/len(batch)).backward()
                    total+=loss.item()
                torch.nn.utils.clip_grad_norm_(m.layer.parameters(),1,error_if_nonfinite=True)
                opt.step()
                losses.append(total/len(batch))
        file=folder/'latest.pt'
        m._save(file)
        return dict(sha=Store(folder).keep_checkpoint(file),losses=losses,seed=SEEDS[k]+day,epochs=epochs,
                    tokens=sum(x[3] for x in bank)*epochs,seconds=monotonic()-start)
    finally:
        m.layer.requires_grad_(False)


