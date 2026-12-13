from .prepare import *
import gc
from time import monotonic


def run(root,split):
    from sequence5.study import torch,AutoTokenizer,AutoModelForCausalLM
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(3101)
    pins=files()
    assert pins==read(root/'files.json')
    if split=='test':
        lock=read(Path('research/GENESIS-01-choices.json'))['founder']
        assert lock==read(Path('research/GENESIS-01-founder.json'))
        assert pins[ARMS[lock['arm']][0]]==lock['reference']
    for name in PINS:
        arms=[arm for arm,(model,fmt) in ARMS.items() if model==name and not (root/f'{split}-{arm}.json').exists()]
        if not arms:
            continue
        tok=AutoTokenizer.from_pretrained(folder(name),local_files_only=True,padding_side='left')
        tok.pad_token=tok.eos_token
        model=AutoModelForCausalLM.from_pretrained(folder(name),local_files_only=True,use_safetensors=True,dtype=torch.float32)
        model.requires_grad_(False)
        model.eval()
        for arm in arms:
            fmt=ARMS[arm][1]
            start=monotonic()
            rows=[]
            samples=list(cases(split))
            for i in range(0,len(samples),4):
                chunk=samples[i:i+4]
                prompts=[render(tok,fmt,c['user']) for c in chunk]
                inputs=tok(prompts,return_tensors='pt',padding=True,add_special_tokens=False)
                with torch.inference_mode():
                    out=model.generate(**inputs,do_sample=False,max_new_tokens=12,pad_token_id=tok.eos_token_id,
                                       eos_token_id=tok.eos_token_id)
                for c,p,y in zip(chunk,prompts,out,strict=True):
                    ids=y[inputs.input_ids.size(1):].tolist()
                    limit=tok.eos_token_id not in ids
                    if not limit:
                        ids=ids[:ids.index(tok.eos_token_id)+1]
                    rows.append(dict(case=c,prompt=p,input_tokens=len(tok.encode(p,add_special_tokens=False)),
                                ids=ids,output=tok.decode(ids,skip_special_tokens=True),limit=limit))
            save(root/f'{split}-{arm}.json',dict(files=pins[name],format=fmt,rows=rows,
                 parameters=sum(p.numel() for p in model.parameters()),seconds=monotonic()-start))
            print(split,arm,flush=True)
        del model
        gc.collect()


if __name__=='__main__':
    root,split=Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        score(root)
    else:
        run(root,split)
