from life14.study import monotonic,language,branches,json


def explore(m,msg,gen):
    from lineage.smollm import torch
    start=monotonic()
    tok=m.tokenizer
    paths=[tok.encode(s,add_special_tokens=False) for s in language()]
    x=tok.apply_chat_template(msg,add_generation_prompt=True)
    ids=[]
    masks=[]
    compute=0
    past=None
    used=0
    with torch.inference_mode():
        while allowed:=branches(paths,ids):
            if len(allowed)==1:
                ids.append(allowed[0])
                continue
            y=torch.tensor([(x+ids)[used:]])
            used+=y.numel()
            compute+=y.numel()
            out=m.model.model(input_ids=y,past_key_values=past,use_cache=True)
            past=out.past_key_values
            hidden=out.last_hidden_state
            logits=m.model.lm_head(hidden[0,-1])
            probs=logits.softmax(0)
            if not masks:
                tokens={json.loads(raw)['name']:path[len(ids)] for raw,path in zip(language(),paths)}
                assert len(set(tokens.values()))==len(allowed)==7
                tool_probs={k:float(probs[i]/probs[allowed].sum()) for k,i in tokens.items()}
            distribution=(logits[allowed]/1.6).softmax(0)
            idx=int(torch.multinomial(distribution,1,generator=gen))
            chosen=allowed[idx]
            masks.append(dict(sample_probability=float(distribution[idx]),position=len(ids),allowed=allowed,chosen=chosen,top=int(logits.argmax()),
                              mass=float(probs[allowed].sum()),prob=float(probs[chosen])))
            ids.append(chosen)
    text=tok.decode(ids)
    assert text in language() and masks
    return dict(tool_probs=tool_probs,text=text,ids=ids,input_tokens=len(x),generated_tokens=len(ids),compute=compute,
                masks=masks,forced=len(ids)-len(masks),prefix='',seconds=monotonic()-start)



