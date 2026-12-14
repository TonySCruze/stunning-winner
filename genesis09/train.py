from random import Random
from time import perf_counter
from genesis05.train import call
from .world import initial,transition,practice,tools
from .prepare import digest,save


def fit(root,model,tok,lesson_source,seed,probe):
    import torch
    start=perf_counter()
    core=model.model
    block=core.layers[-1]
    mlp=block.mlp
    cache=[]
    traces=[]
    seen=[]
    hook=block.post_attention_layernorm.register_forward_pre_hook(lambda m,args:seen.append(args[0]))
    with torch.no_grad():
        for chat,text,schema in lesson_source():
            p=tok.apply_chat_template(chat,tools=schema,enable_thinking=False,add_generation_prompt=True,tokenize=False)
            prefix=tok.encode(p,add_special_tokens=False)
            ids=tok.encode(p+text+'<|im_end|>',add_special_tokens=False)
            assert ids[:len(prefix)]==prefix and ids[-1]==tok.eos_token_id
            y=torch.tensor(ids[len(prefix):])
            out=core(input_ids=torch.tensor([ids[:-1]]),use_cache=False)
            h=seen.pop()[0,-len(y):].clone()
            z=block.post_attention_layernorm(h)
            torch.testing.assert_close(core.norm(h+mlp(z)),out.last_hidden_state[0,-len(y):],atol=.002,rtol=.002)
            cache.append((h,z,y,None))
            traces.append(dict(prompt=p,target=text,tokens=len(y)))
    hook.remove()
    save(root/'lessons.json',traces)
    opt=torch.optim.AdamW(mlp.parameters(),lr=1e-5)
    rng=Random(seed)
    history=[]
    snapshots=[probe(model,block,tok,cache,traces)]
    responses=[]
    stops=[tok.eos_token_id,tok.convert_tokens_to_ids('<|endoftext|>')]
    def logits(h,z):
        return model.lm_head(core.norm(h+mlp(z)))
    mlp.requires_grad_(True)
    for epoch in range(3):
        order=list(range(6,30))
        rng.shuffle(order)
        losses=[]
        for k in range(8):
            ix=(epoch*8+k)%6
            feedback=None
            if k in (0,1):
                ix=2*epoch+k
                c=list(practice())[ix]
                chat=initial(c,'plain')
                inputs=tok(traces[ix]['prompt'],add_special_tokens=False,return_tensors='pt')
                with torch.no_grad():
                    ids=model.generate(**inputs,do_sample=False,max_new_tokens=48,
                        eos_token_id=stops,pad_token_id=tok.pad_token_id)[0,inputs.input_ids.shape[1]:].tolist()
                ended=ids[-1] in stops
                row=dict(text=tok.decode(ids[:-1] if ended else ids),ended=ended)
                event,msg=transition(chat,c,row)
                feedback=1 if event=='done' else -1
                responses.append(dict(**row,update=len(snapshots),item=c['parcel'],event=event,
                    message=msg,reward=feedback,first=ids[0],tokens=len(ids)))
            opt.zero_grad(set_to_none=True)
            h,z,y,_=cache[ix]
            pred=logits(h,z)
            loss=torch.nn.functional.cross_entropy(pred,y)
            if feedback:
                first=ids[0]
                # Binary environmental credit on initiating a reply versus another tool.
                if feedback>0:
                    loss=loss-0.25*pred[0].log_softmax(0)[first]
                elif first!=int(y[0]):
                    alt=pred[0].clone()
                    alt[first]=-torch.inf
                    loss=loss+0.25*(pred[0].logsumexp(0)-alt.logsumexp(0))
            batch=[cache[t] for t in order[3*k:3*k+3]]
            h,z,y=[torch.cat(x) for x in list(zip(*batch))[:3]]
            replay=torch.nn.functional.cross_entropy(logits(h,z),y,reduction='none')
            loss=loss+sum(v.mean() for v in replay.split([len(x[2]) for x in batch]))
            (loss/4).backward()
            torch.nn.utils.clip_grad_norm_(mlp.parameters(),1.,error_if_nonfinite=True)
            opt.step()
            losses.append(loss.item()/4)
            snapshots.append(probe(model,block,tok,cache,traces))
        file=root/f'epoch{epoch+1}.pt'
        torch.save(mlp.state_dict(),file)
        history.append(dict(losses=losses,sha=digest(file),order=order))
        save(root/'probabilities.json',snapshots)
        save(root/'practice.json',responses)
        print(epoch+1,losses[-1],flush=True)
    mlp.requires_grad_(False)
    save(root/'fit.json',dict(history=history,seconds=perf_counter()-start,
        trainable=sum(p.numel() for p in mlp.parameters()),tokens=sum(t['tokens'] for t in traces)))
