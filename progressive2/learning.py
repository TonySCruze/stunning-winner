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
            ids, labels = tensors(tokenizer, row['prompt'], row['target'])
            optimizer.zero_grad(set_to_none=True)
            loss = model(input_ids=ids, labels=labels).loss
            if not torch.isfinite(loss):
                raise ArithmeticError('Nonfinite loss')
            loss.backward()
            torch.nn.utils.clip_grad_norm_(layer.parameters(), 1., error_if_nonfinite=True)
            optimizer.step()
        history.append([task, current['number'], earlier_task, earlier['number']])
    return optimizer, history


@torch.inference_mode()
def predict(model, tokenizer, prompt, examples=()):
    model.eval()
    context = prompt_with_memory(prompt, examples)
    scores = []
    for target in (' yes', ' no'):
        ids, labels = tensors(tokenizer, context, target)
        logits = model(input_ids=ids).logits[:, :-1, :]
        shifted = labels[:, 1:]
        mask = shifted != -100
        safe = shifted.masked_fill(~mask, 0)
        values = logits.log_softmax(-1).gather(-1, safe.unsqueeze(-1)).squeeze(-1)
        scores.append(float((values * mask).sum()))
    return (' yes' if scores[0] >= scores[1] else ' no'), scores
