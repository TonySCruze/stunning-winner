from pathlib import Path
import sys,time
from autoresearch.runner import save,read
from .prepare import roster,checkpoint
from .design import operation_prompts,obs_prompts,OPS,DEV,DEV_OBS


def render(tok,q,prefix):
    messages=[dict(role="user",content=q)]
    raw=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
    ids=tok.apply_chat_template(messages,add_generation_prompt=True)
    assert raw.endswith("<|im_start|>assistant\n")
    assert tok.encode(raw,add_special_tokens=False)==ids
    ids=ids+tok.encode(prefix,add_special_tokens=False)
    assert tok.decode(ids)==raw+prefix and len(ids)<=256
    return ids


def choices(tok,logits,labels,space):
    ids=[tok.encode(space+s,add_special_tokens=False) for s in labels]
    assert all(len(x)==1 for x in ids)
    legal=[x[0] for x in ids]
    scores=logits[legal].double()
    return dict(ids=legal,labels=list(labels),probs=scores.softmax(0).tolist(),
                mass=logits.double().softmax(0)[legal].sum().item(),choice=int(scores.argmax()))


def probe(m,cases,observations):
    from lineage.smollm import torch
    t=time.monotonic()
    tok=m.tokenizer
    model=m.model
    model.eval()
    rows=[]
    for i,(kind,q,_) in enumerate(cases):
        for arm,(prompt,prefix) in operation_prompts(q,i).items():
            rows.append(dict(kind=kind,index=i,arm=arm,prompt=prompt,prefix=prefix))
    for i,item in enumerate(observations):
        for arm,(prompt,prefix) in obs_prompts(*item).items():
            rows.append(dict(kind="observation",index=i,arm=arm,prompt=prompt,prefix=prefix))
    for r in rows:
        r["input_ids"]=render(tok,r["prompt"],r["prefix"])
    checks=[]
    with torch.inference_mode():
        for i in range(0,len(rows),6):
            batch=rows[i:i+6]
            width=max(len(r["input_ids"]) for r in batch)
            lengths=[len(r["input_ids"]) for r in batch]
            mask=torch.tensor([[0]*(width-n)+[1]*n for n in lengths])
            x=torch.tensor([[tok.eos_token_id]*(width-len(r["input_ids"]))+r["input_ids"] for r in batch])
            result=model.generate(input_ids=x,attention_mask=mask,do_sample=False,max_new_tokens=16,
                                  return_dict_in_generate=True,output_logits=True)
            for j,r in enumerate(batch):
                logits=result.logits[0][j]
                ids=result.sequences[j,width:].tolist()
                assert int(logits.argmax())==ids[0]
                if tok.eos_token_id in ids:
                    ids=ids[:ids.index(tok.eos_token_id)+1]
                r.update(ids=ids,text=tok.decode(ids,skip_special_tokens=True),
                         capped=ids[-1]!=tok.eos_token_id,top=tok.decode(ids[:1]))
                if r["kind"]!="observation":
                    labels={"letters":"ABCD","symbols":"+-*/"}.get(r["arm"],("add","sub","mul","div"))
                    r["bare"]=choices(tok,logits,labels,"")
                    r["spaced"]=choices(tok,logits,labels," ")
                    r["names"]=choices(tok,logits,OPS," ")
                    r["nouns"]=choices(tok,logits,("addition","subtraction","multiplication","division")," ")
            j=lengths.index(min(lengths))
            single=torch.tensor([batch[j]["input_ids"]])
            z=model(input_ids=single,attention_mask=torch.ones_like(single),use_cache=False,
                    logits_to_keep=1).logits[0,-1]
            checks.append(dict(row=i+j,padding=width-lengths[j],
                               max_delta=(z-result.logits[0][j]).abs().max().item(),
                               same_top=int(z.argmax())==int(result.logits[0][j].argmax())))
    return dict(rows=rows,batch_checks=checks,seconds=time.monotonic()-t,
                example=tok.decode(rows[0]["input_ids"]),template=tok.chat_template)


def main(root,phase):
    from lineage.smollm import SmolLM,state_hash
    if phase=="dev":
        questions,obs=DEV,DEV_OBS
    elif phase=="test":
        from .held import TEST,OBS
        questions,obs=TEST,OBS
    else:
        raise ValueError("Inference only")
    m=SmolLM()
    assert not any(p.requires_grad for p in m.model.parameters())
    for key,sha in roster().items():
        path=root/f"{phase}-{key}.json"
        if key=="stock":
            m.layer.load_state_dict(m.original)
        else:
            m.validate(checkpoint(key,sha))
        before=state_hash(m.layer)
        if not path.exists():
            data=probe(m,questions,obs)
            assert state_hash(m.layer)==before
            save(path,dict(sha=sha,layer=before,**data))
        assert read(path)["sha"]==sha
        print(key,"complete",flush=True)


if __name__=="__main__":
    main(Path(sys.argv[1]),sys.argv[2])
