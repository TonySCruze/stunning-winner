"""Score candidate answers and a small held-out language-loss probe."""
import math
import torch
from .data import TASKS
from .learning import predict, tensors

# A tiny stability probe, not a comprehensive measure of language ability.
# These texts are never used as adaptation experiences or replay memory.
LANGUAGE_PROBE = (
    ('The sun rises in the', ' east.'),
    ('Birds can fly through the', ' sky.'),
    ('A book has many', ' pages.'),
    ('Water freezes when it is very', ' cold.'),
    ('A doctor works in a', ' hospital.'),
    ('The opposite of hot is', ' cold.'),
)


@torch.inference_mode()
def language_loss(model, tokenizer):
    model.eval()
    losses = []
    for prompt, target in LANGUAGE_PROBE:
        ids, labels = tensors(tokenizer, prompt, target)
        loss = float(model(input_ids=ids, labels=labels).loss)
        if not math.isfinite(loss):
            raise ArithmeticError('Nonfinite language-probe loss')
        losses.append(loss)
    return losses


def accuracy(model, tokenizer, rows, memory=None):
    output = {}
    for task in TASKS:
        examples = memory.get(task, ()) if memory is not None else ()
        answers = []
        for row in rows[task]:
            prediction, scores = predict(model, tokenizer, row['prompt'], examples)
            answers.append(dict(number=row['number'], predicted=prediction,
                                target=row['target'], scores=scores))
        output[task] = answers
    return output


def summarize(scores, learned):
    if not learned or any(t not in TASKS for t in learned):
        raise ValueError('Invalid learned tasks')
    means = {task: sum(x['predicted'] == x['target'] for x in scores[task])/len(scores[task])
             for task in learned}
    return dict(per_task=means, overall=sum(means.values())/len(means))
