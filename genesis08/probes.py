def snapshot(model,block,tok,cache,traces):
    """Training examples only. Compare probabilities at the first differing token."""
    import torch
    from genesis05.train import call
    a,b = [tok.encode(t,add_special_tokens=False) for t in (call('lookup','x'),call('place','x'))]
    pos = next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)
    done = tok.encode('Done',add_special_tokens=False)[0]
    rows = []
    with torch.no_grad():
        for (h,z,labels,_),trace in zip(cache,traces):
            stop = trace['target']=='Done'
            j = 0 if stop else pos
            options = [done,a[0]] if stop else [a[j],b[j]]
            assert int(labels[j]) in options
            rows.append((h[j],z[j],options))
        h,z = [torch.stack(list(v)) for v in list(zip(*rows))[:2]]
        probs = model.lm_head(model.model.norm(h+block.mlp(z))).softmax(-1)
        return [p[opts].tolist() for p,(_,_,opts) in zip(probs,rows)]
