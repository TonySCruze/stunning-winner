from life14.study import monotonic,Random,Store,objective
from life16.prepare import SEEDS,WEIGHTS


def fit(m,bank,folder,k,day,arm,n,labels,factors):
    from lineage.smollm import torch
    start=monotonic()
    m.layer.requires_grad_(True)
    rng=Random(SEEDS[k]+day)
    epochs=3
    opt=torch.optim.AdamW(m.layer.parameters(),lr=0.000035,weight_decay=0)
    losses=[]
    trace=[]
    try:
        weight=WEIGHTS[arm]
        order=list(range(len(bank) if weight else n))
        for epoch in range(epochs):
            rng.shuffle(order)
            size=len(order)
            for b in range(0,len(order),size):
                batch=order[b:b+size]
                opt.zero_grad()
                total=0
                for j in batch:
                    args,kwargs,choices,length,ref,success=bank[j]
                    out=m.layer(*args,**kwargs)
                    h=m.model.model.norm(out[0] if isinstance(out,tuple) else out)
                    terms=[]
                    for pos,allowed,target in choices:
                        logits=m.model.lm_head.weight[allowed]@h[0,pos]
                        terms.append(logits.log_softmax(0)[target])
                    loss=sum(objective(torch,t.double(),sign) for t,sign in zip(terms,labels[j],strict=True)) if j in labels else objective(torch,sum(terms).double(),success)
                    loss=loss*factors[j]
                    if j>=n:
                        loss=loss*weight
                        trace.append(dict(epoch=epoch,index=j-n,signs=labels.get(j,[success]),
                                          coefficient=weight*factors[j]/n,weighted_loss=loss.item()/n))
                    (loss/n).backward()
                    total+=loss.item()
                torch.nn.utils.clip_grad_norm_(m.layer.parameters(),1,error_if_nonfinite=True)
                opt.step()
                losses.append(total/n)
        file=folder/'latest.pt'
        m._save(file)
        return dict(sha=Store(folder).keep_checkpoint(file),losses=losses,seed=SEEDS[k]+day,epochs=epochs,
                    trace=trace,weight=weight,awake=n,simulated=len(order)-n,tokens=sum(bank[j][3] for j in order)*epochs,seconds=monotonic()-start)
    finally:
        m.layer.requires_grad_(False)


