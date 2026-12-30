"""Stagewise fits. Final scores are accessible only after the decision lock."""
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

import torch
from combined.study import read, write
from .config import ARMS, CHOICE, DEV, MODEL, SPLIT_SEED, STEPS, TEST
from .data import TASKS, dataset, fingerprint
from .evaluate import accuracy, language_loss, LANGUAGE_PROBE
from .learning import build_memory, train_stage, prompt_with_memory
from .prepare import fingerprints


def locked(root):
    from autoresearch.runner import committed, digest
    committed(CHOICE)
    receipt = read(root/'development.json')
    if receipt['decisions'] != digest(CHOICE):
        raise ValueError('Choice receipt mismatch')
    return read(CHOICE)


def state_hash(layer):
    h = hashlib.sha256()
    for key, tensor in sorted(layer.state_dict().items()):
        h.update(key.encode()); h.update(tensor.detach().contiguous().numpy().tobytes())
    return h.hexdigest()


def run(root, seed, phase, verify=False):
    sys.path.insert(0, str(Path('local_deps').resolve()))
    from transformers import AutoModelForCausalLM, AutoTokenizer

    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(seed)
    data = dataset(SPLIT_SEED)
    experience = data['experience']
    split = 'development' if phase == 'dev' else 'test'
    rows = data[split]
    memory = build_memory(experience)
    ref = fingerprints()
    if ref != read(root/'reference.json'):
        raise ValueError('Reference dependencies changed')
    tokenizer = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    meta = dict(seed=seed, phase=phase, split=split, dataset=fingerprint(data),
                reference=ref, steps=STEPS)
    for arm in ARMS:
        torch.manual_seed(seed)
        model = AutoModelForCausalLM.from_pretrained(MODEL, local_files_only=True, dtype=torch.float32)
        original_params = sum(p.numel() for p in model.parameters())
        if original_params != 134515008:
            raise ValueError('Unexpected model size')
        model.requires_grad_(False)
        model.model.layers[-1].requires_grad_(True)
        record = root/f'{phase}-{seed}-{arm}.json'
        old = read(record) if record.exists() else None
        if old and old['meta'] != meta | {'arm': arm}:
            raise ValueError('Record metadata mismatch')
        if verify and not old:
            raise ValueError('Missing record for replay')
        stages = []
        for index in range(4):
            checkpoint = root/f'{phase}-{seed}-{arm}-{index}.pt'
            history = []
            fit_start = time.monotonic()
            if index:
                if shutil.disk_usage(root).free < 1_500_000_000:
                    raise OSError('Insufficient disk space for safe checkpointing')
                tmp = checkpoint.with_suffix('.tmp')
                before_hash = state_hash(model.model.layers[-1])
                if checkpoint.exists() and not verify:
                    saved = torch.load(checkpoint, map_location='cpu', weights_only=True)
                    if saved['metadata'] != meta | {'arm': arm, 'stage': index}:
                        raise ValueError('Checkpoint mismatch')
                    if saved['before_hash'] != before_hash:
                        raise ValueError('Checkpoint parent mismatch')
                    model.model.layers[-1].load_state_dict(saved['layer'], strict=True)
                    if state_hash(model.model.layers[-1]) != saved['after_hash']:
                        raise ValueError('Checkpoint tensor fingerprint mismatch')
                    history = saved['history']
                    if len(history) != STEPS or not saved['optimizer']['state']:
                        raise ValueError('Incomplete checkpoint')
                else:
                    optimizer, history = train_stage(model, tokenizer, experience, index-1, arm,
                                                      seed*100+index, steps=STEPS)
                    value = {'layer': model.model.layers[-1].state_dict(), 'optimizer': optimizer.state_dict(),
                             'metadata': meta | {'arm': arm, 'stage': index}, 'history': history,
                             'before_hash': before_hash, 'after_hash': state_hash(model.model.layers[-1])}
                    if verify:
                        saved = torch.load(checkpoint, map_location='cpu', weights_only=True)
                        if (saved['metadata'] != value['metadata'] or saved['history'] != history or
                            saved['before_hash'] != value['before_hash'] or saved['after_hash'] != value['after_hash']):
                            raise ValueError('Checkpoint mismatch')
                        for key, tensor in value['layer'].items():
                            if not torch.equal(tensor, saved['layer'][key]):
                                raise ValueError('Checkpoint tensor mismatch')
                    else:
                        torch.save(value, tmp)
                        tmp.replace(checkpoint)
            fit_seconds = time.monotonic() - fit_start
            active_memory = ({t: memory[t] for t in TASKS[:index]} if arm == 'combined' else None)
            eval_start = time.monotonic()
            scores = accuracy(model, tokenizer, rows, active_memory)
            no_memory = accuracy(model, tokenizer, rows, None) if arm == 'combined' and index else scores
            probe = language_loss(model, tokenizer)
            inference_tokens = sum(len(tokenizer.encode(prompt_with_memory(row['prompt'],
                                   active_memory.get(task, ()) if active_memory else ()) + target,
                                   add_special_tokens=False)) for task in TASKS for row in rows[task]
                                   for target in (' yes', ' no'))
            unassisted_tokens = (sum(len(tokenizer.encode(row['prompt'] + target, add_special_tokens=False))
                                     for task in TASKS for row in rows[task] for target in (' yes', ' no'))
                                 if arm == 'combined' and index else 0)
            probe_tokens = sum(len(tokenizer.encode(prompt + target, add_special_tokens=False))
                               for prompt, target in LANGUAGE_PROBE)
            lookup = {(t, row['number']): row for t in TASKS for row in experience[t]}
            training_tokens = sum(len(tokenizer.encode(lookup[t, n]['prompt'] + lookup[t, n]['target'],
                                                       add_special_tokens=False))
                                  for a, b, c, d in history for t, n in ((a, b), (c, d)))
            stages.append(dict(stage=index, training_tokens=training_tokens,
                               unassisted_tokens=unassisted_tokens, probe_tokens=probe_tokens,
                               layer_sha256=state_hash(model.model.layers[-1]),
                               history=history, scores=scores, unassisted=no_memory,
                               language_loss=probe, inference_tokens=inference_tokens,
                               memory_bytes=len(json.dumps(active_memory or {}, sort_keys=True).encode()),
                               fit_seconds=fit_seconds, eval_seconds=time.monotonic()-eval_start,
                               checkpoint_bytes=checkpoint.stat().st_size if index else 0))
        result = dict(meta=meta | {'arm': arm}, resident=original_params,
                      trainable=sum(p.numel() for p in model.parameters() if p.requires_grad), stages=stages)
        if old:
            for index in range(4):
                stages[index]['fit_seconds'] = old['stages'][index]['fit_seconds']
                stages[index]['eval_seconds'] = old['stages'][index]['eval_seconds']
        if verify:
            if old != result:
                raise ValueError('Replay mismatch')
        else:
            write(record, result)
        del model


def records(root, phase):
    seeds = DEV if phase == 'dev' else TEST
    return [read(root/f'{phase}-{seed}-{arm}.json') for seed in seeds for arm in ARMS]


if __name__ == '__main__':
    root, phase = Path(sys.argv[1]), sys.argv[2]
    if phase == 'dev':
        seeds, runphase, verify = DEV, 'dev', False
    elif phase in ('test', 'verify'):
        locked(root)
        seeds, runphase, verify = TEST, 'test', phase == 'verify'
    else:
        raise ValueError('Invalid phase')
    start = time.monotonic()
    for seed in seeds:
        run(root, seed, runphase, verify)
        print(phase, seed, 'elapsed seconds', round(time.monotonic()-start, 2), flush=True)
