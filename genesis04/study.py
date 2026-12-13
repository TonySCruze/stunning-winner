import sys
from pathlib import Path
from time import perf_counter
from .prepare import MODEL, MODES, SEED, cases, save, read


class Presence:
    def __init__(self, start, penalty):
        self.start, self.penalty = start, penalty

    def __call__(self, input_ids, scores):
        penalty = scores.new_zeros(scores.shape)
        penalty.scatter_(1, input_ids[:,self.start:], self.penalty)
        return scores - penalty


def final(ids, thinking, close, stops):
    stop = next((i for i,t in enumerate(ids) if t in stops),len(ids))
    visible = ids[:stop]
    if thinking:
        visible = visible[visible.index(close)+1:] if close in visible else []
    return visible, stop < len(ids), min(len(ids),stop+1)


def run(root, split):
    sys.path.insert(0,str(Path('runs/qwen-deps').resolve()))
    import torch
    torch.set_num_threads(3)
    import transformers
    from transformers import AutoTokenizer, Qwen3_5ForCausalLM
    assert transformers.__version__ == '5.4.0'
    tok = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    tok.padding_side = 'left'
    model = Qwen3_5ForCausalLM.from_pretrained(
        MODEL, dtype=torch.bfloat16, local_files_only=True).float().eval().requires_grad_(False)
    assert sum(p.numel() for p in model.parameters()) == 752393024
    stops = [tok.convert_tokens_to_ids(t) for t in ('<|im_end|>', '<|endoftext|>')]
    close, = tok.encode('</think>',add_special_tokens=False)
    assert tok.eos_token_id in stops and len(set(stops+[close])) == 3
    tasks = list(cases(split))
    records = {}
    for mode, limit in MODES.items():
        thinking = mode == 'thinking'
        start = perf_counter()
        rows = []
        torch.manual_seed(SEED)
        for offset in range(0,len(tasks),8):
            prompts = [tok.apply_chat_template([dict(role='user',content=q)], tokenize=False,
                       enable_thinking=thinking,add_generation_prompt=True)
                       for _,_,q,_ in tasks[offset:offset+8]]
            assert all(p.rstrip().endswith('<think>' if thinking else '</think>') for p in prompts)
            x = tok(prompts,padding=True,return_tensors='pt',add_special_tokens=False)
            width = x.input_ids.shape[1]
            with torch.inference_mode():
                out = model.generate(**x, max_new_tokens=limit, do_sample=True,
                    temperature=1.,top_k=20,top_p=.95 if thinking else 1.,
                    logits_processor=[Presence(width,1.5 if thinking else 2.)],
                    eos_token_id=stops,pad_token_id=tok.pad_token_id)
            for prompt,ids in zip(prompts,out[:,width:].tolist()):
                answer,ended,n = final(ids,thinking,close,stops)
                rows.append(dict(prompt=prompt,answer=tok.decode(answer),ended=ended,tokens=n))
            print(mode,len(rows),round(perf_counter()-start,2),flush=True)
        records[mode] = dict(rows=rows,seconds=perf_counter()-start)
        save(root/f'{split}.json',records)


if __name__ == '__main__':
    root, split = Path(sys.argv[1]), sys.argv[2]
    if split == 'verify':
        from .score import score
        assert score(root) == read(Path('research/GENESIS-04.json'))
    else:
        run(root,split)
