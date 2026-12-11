"""Training and evaluation primitives for the proposed language study.

The caller supplies only experience rows to train(). Protected data is handled
by the evaluator and must never be passed into training or memory construction.
"""
import random
import torch

from .data import TASKS


def build_memory(experience):
    if set(experience) != set(TASKS):
        raise ValueError('Experience task roster mismatch')
    return {task: tuple(next(row for row in experience[task] if row['target'] == label)
                        for label in (' yes', ' no')) for task in TASKS}


def prompt_with_memory(prompt, examples):
    return ''.join(row['prompt'] + row['target'] + '\n' for row in examples) + prompt


def tensors(tokenizer, prompt, target):
    prefix = tokenizer(prompt, add_special_tokens=False, return_tensors='pt')['input_ids']
    full = tokenizer(prompt + target, add_special_tokens=False, return_tensors='pt')['input_ids']
    # Tokenization across the boundary can change the final prefix token.
    if not torch.equal(prefix, full[:, :prefix.shape[1]]) or full.shape[1] <= prefix.shape[1]:
        raise ValueError('Prompt/answer tokenization boundary is unstable')
    labels = full.clone()
    labels[:, :prefix.shape[1]] = -100
    return full, labels


def train_stage(model, tokenizer, experience, task_index, arm, seed, steps=20):
    if arm not in ('combined', 'continued') or not 0 <= task_index < len(TASKS):
        raise ValueError('Invalid arm or task')
    if set(experience) != set(TASKS) or any(not experience[t] for t in TASKS):
        raise ValueError('Missing experience data')
    model.requires_grad_(False)
    layer = model.model.layers[-1]
    layer.requires_grad_(True)
    optimizer = torch.optim.AdamW(layer.parameters(), lr=1e-5)
    current_rng = random.Random(seed)
    replay_rng = random.Random(seed + 100000)
    task = TASKS[task_index]
    prior = [(name, row) for name in TASKS[:task_index] for row in experience[name]]
    history = []
    model.train()
    for _ in range(steps):
        current = current_rng.choice(experience[task])
        earlier_task, earlier = replay_rng.choice(prior) if prior and arm == 'combined' else (task, current)
        for row in (current, earlier):
            chat = tokenizer.apply_chat_template([{'role': 'user', 'content': row['prompt']}], tokenize=False, add_generation_prompt=True)
            ids, labels = tensors(tokenizer, chat, row['target'])
            optimizer.zero_grad(set_to_none=True)
            loss = model(input_ids=ids, labels=labels).loss
            if not torch.isfinite(loss):
                raise ArithmeticError('Nonfinite loss')
            loss.backward()
            torch.nn.utils.clip_grad_norm_(layer.parameters(), 1., error_if_nonfinite=True)
            optimizer.step()
        history.append([task, current['number'], earlier_task, earlier['number']])
    return optimizer, history


def parse(raw):
    import re
    match = re.match(r'^\s*(yes|no)\b', raw, re.I)
    return ' ' + match.group(1).lower() if match else ' invalid'


@torch.inference_mode()
def predict(model, tokenizer, prompt, examples=(), seed=0):
    model.eval()
    context = prompt_with_memory(prompt, examples)
    inputs = tokenizer.apply_chat_template([{'role':'user','content':context}],
                 tokenize=True, add_generation_prompt=True, return_dict=True, return_tensors='pt')
    torch.manual_seed(seed)
    out = model.generate(**inputs, max_new_tokens=50, temperature=.2, top_p=.9, do_sample=True)
    generated = out[0, inputs['input_ids'].shape[1]:]
    raw = tokenizer.decode(generated, skip_special_tokens=True)
    prediction = parse(raw)
    return prediction, raw, inputs['input_ids'].numel(), generated.numel()
