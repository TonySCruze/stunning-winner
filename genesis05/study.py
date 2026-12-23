from time import perf_counter
from .prepare import Path,sys,SEED,read,save
from .world import cases,initial,advance,TOOLS,LIMIT,ARMS
from genesis04.prepare import MODEL
from genesis04.study import final


def run(root,split,*,case_source=cases,lesson_source=None,parent=None,seed=SEED,start_chat=initial,batch=6,transition=advance,probe=None,trainer=None,schemas=None,checkpoints=None):
    sys.path.insert(0,str(Path('runs/qwen-deps').resolve()))
    import torch
    torch.set_num_threads(3)
    torch.manual_seed(seed)
    import transformers as hf
    assert hf.__version__ == '5.4.0'
    tok = hf.AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
    tok.padding_side = 'left'
    model = hf.Qwen3_5ForCausalLM.from_pretrained(
        MODEL,dtype=torch.bfloat16,local_files_only=True).float().eval().requires_grad_(False)
    assert sum(p.numel() for p in model.parameters()) == 752393024
    stops = [tok.convert_tokens_to_ids(t) for t in ('<|im_end|>','<|endoftext|>')]
    data = {}
    if parent is not None:
        model.model.layers[-1].mlp.load_state_dict(torch.load(parent,weights_only=True,map_location='cpu'))
    tasks = list(case_source(split))
    arms = checkpoints or {'plain':None,'trained':3}
    fitted = False
    for arm,epoch in arms.items():
        if epoch is not None:
            from .train import fit
            if split == 'dev' and not fitted:
                fitted = True
                (trainer or fit)(root,model,tok,lesson_source,seed,probe)
            model.model.layers[-1].mlp.load_state_dict(torch.load(
                root/f'epoch{epoch}.pt',weights_only=True,map_location='cpu'))
        start = perf_counter()
        logs = [[] for c in tasks]
        chats = [start_chat(c,arm) for c in tasks]
        for offset in range(0,len(tasks),batch):
            active = list(range(offset,min(len(tasks),offset+batch)))
            for turn in range(LIMIT):
                if not active:
                    break
                prompts = [tok.apply_chat_template(chats[i],tools=schemas(tasks[i]) if schemas else TOOLS,enable_thinking=False,
                           add_generation_prompt=True,tokenize=False) for i in active]
                assert all(p.rstrip().endswith('</think>') for p in prompts)
                x = tok(prompts,return_tensors='pt',padding=True,add_special_tokens=False)
                width = x.input_ids.shape[1]
                with torch.inference_mode():
                    out = model.generate(**x,do_sample=False,max_new_tokens=64,
                                         pad_token_id=tok.pad_token_id,eos_token_id=stops)
                pending = []
                for j,i in enumerate(active):
                    ids,ended,n = final(out[j,width:].tolist(),False,None,stops)
                    row = dict(prompt=prompts[j],text=tok.decode(ids),tokens=n,
                               inputs=int(x.attention_mask[j].sum()),ended=ended)
                    row['event'],row['feedback'] = transition(chats[i],tasks[i],row)
                    logs[i].append(row)
                    if row['event'] not in ('placed','done','extra'):
                        pending.append(i)
                active = pending
                print(arm,offset,turn,len(active),round(perf_counter()-start,1),flush=True)
        data[arm] = dict(logs=logs,seconds=perf_counter()-start)
        save(root/f'{split}.json',data)


if __name__ == '__main__':
    root,split = Path(sys.argv[1]),sys.argv[2]
    if split=='verify':
        from .score import score
        assert score(root)==read(Path('research/GENESIS-05.json'))
    else:
        run(root,split)
