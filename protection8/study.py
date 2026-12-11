import sys,shutil
from pathlib import Path
from sequence5.study import torch,AutoTokenizer,AutoModelForCausalLM,rest_hash
from naturalstudy.config import MODEL
from naturalstudy.study import state_hash
from naturalstudy.prepare import fingerprints
from autoresearch.runner import read,save,digest,committed
from continualstudy.study import answer
from .design import ARMS,WORLDS,cases,credit

def normalize(values):
    mean=sum(t.sum() for t in values.values())/sum(t.numel() for t in values.values())
    return {k:v/mean.clamp_min(1e-20) for k,v in values.items()}

def penalty(layer,anchor,importance):
    return sum((importance[k]*(v-anchor[k]).square()).sum() for k,v in layer.named_parameters())/sum(v.numel() for v in layer.parameters())

def run(root,phase):
    if phase=="test":
        path=Path("research/LM-N08-choices.json")
        committed(path)
        assert digest(path)==read(root/"development.json")["decisions"]
    reference=read(root/"reference.json")
    assert fingerprints()==reference["reference"]
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
    records=[]
    for world in WORLDS[phase]:
        old,new,controls=cases(phase,world)
        model=AutoModelForCausalLM.from_pretrained(MODEL,local_files_only=True,dtype=torch.float32)
        model.requires_grad_(False)
        layer=model.model.layers[-1]
        layer.requires_grad_(True)
        assert sum(p.numel() for p in model.parameters())==134515008
        assert sum(p.numel() for p in model.parameters() if p.requires_grad)==3540096
        parent=Path(f"runs/LM-N05/{phase}-w{world}-combined-4.pt")
        assert digest(parent)==reference["parents"][str(parent)]
        ck=torch.load(parent,weights_only=True)
        layer.load_state_dict(ck["layer"])
        assert state_hash(layer)==ck["after"]
        anchor={k:v.detach().clone() for k,v in layer.named_parameters()}
        fixed=rest_hash(model,layer)
        def encode(row, complete=True):
            messages=[dict(role="user",content=row["teach"])]
            prefix=tok.apply_chat_template(messages,add_generation_prompt=True,return_tensors="pt")
            if not complete:
                return prefix
            messages.append(dict(role="assistant",content=row["reply"]))
            ids=tok.apply_chat_template(messages,return_tensors="pt")
            assert torch.equal(ids[:,:prefix.shape[1]],prefix)
            labels=ids.clone()
            labels[:,:prefix.shape[1]]=-100
            return ids,labels
        def ce(row):
            ids,labels=encode(row)
            return model(input_ids=ids,labels=labels).loss
        # Empirical diagonal Fisher on prior taught answers.
        fisher={k:torch.zeros_like(v) for k,v in anchor.items()}
        model.eval()
        targets=[]
        for row in old:
            model.zero_grad()
            ce(row).backward()
            for k,v in layer.named_parameters():
                fisher[k].add_(v.grad.detach().square()/len(old))
            with torch.inference_mode():
                targets.append(model(input_ids=encode(row,False),logits_to_keep=1).logits[0,-1].detach().clone())
        fisher=normalize(fisher)
        # SI path importance from a short old-experience calibration trajectory.
        omega={k:torch.zeros_like(v) for k,v in anchor.items()}
        opt=torch.optim.AdamW(layer.parameters(),lr=3e-4)
        model.train()
        for row in old:
            model.zero_grad()
            ce(row).backward()
            grads={k:v.grad.detach().clone() for k,v in layer.named_parameters()}
            before={k:v.detach().clone() for k,v in layer.named_parameters()}
            torch.nn.utils.clip_grad_norm_(layer.parameters(),1,error_if_nonfinite=True)
            opt.step()
            with torch.no_grad():
                for k,v in layer.named_parameters():
                    omega[k].add_(-grads[k]*(v-before[k]))
        importance=normalize({k:v.clamp_min(0)/((dict(layer.named_parameters())[k].detach()-anchor[k]).square()+1e-3) for k,v in omega.items()})
        layer.load_state_dict(anchor)
        assert state_hash(layer)==ck["after"]
        cache={}
        def evaluate(arm,stage):
            h=state_hash(layer)
            if h not in cache:
                outputs=[]
                for i,row in enumerate(old+new+controls):
                    result=answer(model,tok,[],row["question"],(6800 if phase=="dev" else 7800)+100*world+i)
                    if i<8:
                        alternatives=[r["target"] for r in old[i//2*2:i//2*2+2]]
                    elif i<10:
                        alternatives=[r["target"] for r in new]
                    else:
                        alternatives=[row["target"]]
                    result["credit"]=credit(result["text"],row["target"],alternatives,instruction=i==10)
                    outputs.append(dict(i=i,question=row["question"],target=row["target"],**result))
                cache[h]=outputs
            return dict(world=world,arm=arm,stage=stage,after=h,frozen=fixed,outcomes=cache[h])
        baseline=evaluate("baseline",0)
        records.append(baseline)
        for arm in ARMS:
            layer.load_state_dict(anchor)
            path=root/f"{phase}-{world}-{arm}.pt"
            history=[]
            if path.exists():
                saved=torch.load(path,weights_only=True)
                assert saved["parent"]==ck["after"]
                layer.load_state_dict(saved["layer"])
                assert state_hash(layer)==saved["after"]
                history=saved["history"]
            else:
                assert shutil.disk_usage(root).free>1500000000
                opt=torch.optim.AdamW(layer.parameters(),lr=3e-4)
                for step in range(32):
                    model.train()
                    model.zero_grad()
                    current=new[step%2]
                    loss=ce(current)
                    ids,_=encode(current)
                    token_count=ids.numel()
                    old_index=step%8
                    if arm in ("replay","ewc_replay"):
                        loss=loss+ce(old[old_index])
                        token_count+=encode(old[old_index])[0].numel()
                    if arm in ("ewc","ewc_replay","combined"):
                        loss=loss+1e5*penalty(layer,anchor,fisher)
                    if arm in ("si","combined"):
                        loss=loss+1e5*penalty(layer,anchor,importance)
                    if arm in ("der","combined"):
                        prefix=encode(old[old_index],False)
                        logits=model(input_ids=prefix,logits_to_keep=1).logits[0,-1]
                        loss=loss+.1*(logits-targets[old_index]).square().mean()
                        token_count+=prefix.numel()
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(layer.parameters(),1,error_if_nonfinite=True)
                    opt.step()
                    history.append(dict(step=step,training_tokens=token_count,loss=float(loss.detach())))
                tmp=path.with_suffix(".tmp")
                torch.save(dict(parent=ck["after"],layer=layer.state_dict(),after=state_hash(layer),history=history),tmp)
                tmp.replace(path)
            result=evaluate(arm,1)
            result["history"]=history
            records.append(result)
            print(phase,world,arm,flush=True)
        assert rest_hash(model,layer)==fixed
        metadata=root/f"{phase}-{world}-protection.pt"
        torch.save(dict(anchor=anchor,fisher=fisher,si=importance,logits=targets,parent=ck["after"]),metadata)
        save(root/f"{phase}-partial.json",records)
        del model
    save(root/f"{phase}.json",records)

if __name__=="__main__":
    run(Path(sys.argv[1]),sys.argv[2])
