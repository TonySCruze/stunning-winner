"""Train the final MLP on complete environmental calls, caching frozen prefixes."""
from random import Random
from time import perf_counter
from .world import initial, advance, SCHEMA, TOOLS
from .prepare import SEED,save,digest

EPOCHS = 3


def call(name,value):
    return f'<tool_call>\n<function={name}>\n<parameter={SCHEMA[name][0]}>\n{value}\n</parameter>\n</function>\n</tool_call>'


def lessons():
    for parcel,a,b in [('tea','red','blue'),('rice','tan','teal'),('wool','mint','peach'),('soap','black','white')]:
        for target,other in [(a,b),(b,a)]:
            for kind,note in enumerate(['The assignment label is blank.',f'The label assigns it to {target}.',
                                        f'The sorter rejected {other} as the wrong bin. The parcel is still here.',
                                        'The assignment label is blank.']):
                case = dict(parcel=parcel,bins=[a,b],target=target,
                            user=f'Sort the {parcel} parcel. The only bins are {a} and {b}. {note}')
                chat = initial(case,'plain')
                if kind == 0:
                    text = call('lookup',parcel)
                    yield chat.copy(),text
                    assert advance(chat,case,dict(text=text,ended=True))[0]=='lookup'
                if kind == 3:
                    # Supplied failed attempt provides context only, never a desired action.
                    assert advance(chat,case,dict(text=call('place',other),ended=True))[0]=='wrong'
                text = call('place',target)
                yield chat.copy(),text
                assert advance(chat,case,dict(text=text,ended=True))[0]=='placed'


def fit(root,model,tok,lesson_source=None,seed=SEED,probe=None):
    import torch
    start = perf_counter()
    core = model.model
    block = core.layers[-1]
    cache = []
    captured = []
    hook = block.post_attention_layernorm.register_forward_pre_hook(
        lambda module,args: captured.append(args[0]))
    traces = []
    with torch.no_grad():
        for chat,text in (lesson_source or lessons)():
            p = tok.apply_chat_template(chat,tools=TOOLS,enable_thinking=False,
                                        add_generation_prompt=True,tokenize=False)
            prefix = tok.encode(p,add_special_tokens=False)
            ids = tok.encode(p+text+'<|im_end|>',add_special_tokens=False)
            assert ids[:len(prefix)] == prefix and ids[-1]==tok.eos_token_id
            labels = torch.tensor(ids[len(prefix):])
            out = core(input_ids=torch.tensor([ids[:-1]]),use_cache=False)
            h = captured.pop()[0,-len(labels):].clone()
            z = block.post_attention_layernorm(h)
            rebuilt = core.norm(h+block.mlp(z))
            torch.testing.assert_close(rebuilt,out.last_hidden_state[0,-len(labels):],atol=.002,rtol=.002)
            weight = 2. if lesson_source and '<function=lookup>' in text else 1.
            if probe:
                weight = 1./len(labels)
            cache.append((h,z,labels,torch.full(labels.shape,weight)))
            traces.append(dict(prompt=p,target=text,tokens=len(labels)))
    hook.remove()
    save(root/'lessons.json',traces)
    mlp = block.mlp.requires_grad_(True)
    opt = torch.optim.AdamW(mlp.parameters(),lr=0.00005)
    rng = Random(seed)
    history = []
    ordered = cache.copy()
    snapshots = [probe(model,block,tok,ordered,traces)] if probe else []
    for epoch in range(EPOCHS):
        rng.shuffle(cache)
        losses = []
        for i in range(0,len(cache),4):
            h,z,y,w = [torch.cat(v) for v in zip(*cache[i:i+4])]
            opt.zero_grad(set_to_none=True)
            logits = model.lm_head(core.norm(h+mlp(z)))
            loss = (torch.nn.functional.cross_entropy(logits,y,reduction='none')*w).sum()/w.sum()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(mlp.parameters(),1.,error_if_nonfinite=True)
            opt.step()
            losses.append(loss.item())
            del logits,loss
        if probe:
            snapshots.append(probe(model,block,tok,ordered,traces))
            save(root/'probabilities.json',snapshots)
        path = root/f'epoch{epoch+1}.pt'
        torch.save(mlp.state_dict(),path)
        history.append(dict(losses=losses,sha=digest(path)))
        print(epoch+1,sum(losses)/len(losses),flush=True)
    save(root/'fit.json',dict(history=history,seconds=perf_counter()-start,
         trainable=sum(p.numel() for p in mlp.parameters()),tokens=sum(t['tokens'] for t in traces)))
    mlp.requires_grad_(False)
