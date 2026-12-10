"""Read-only scoring. No gradient, optimizer, memory lookup or teacher."""
import torch
from .world import examples, N


@torch.inference_mode()
def evaluate(model, table):
    model.eval()
    scores = {}
    for split in ("single", "seen", "novel"):
        inputs, labels = examples(table, split)
        probs = model(inputs).softmax(-1)
        if not torch.isfinite(probs).all():
            raise ArithmeticError("Nonfinite probabilities")
        certainty, guess = probs.max(1)
        hits = guess.eq(labels)
        scores[split] = dict(n=len(labels), correct=int(hits.sum()),
                             accuracy=float(hits.double().mean()),
                             mean_max_probability=float(certainty.mean()),
                             brier=float(((probs - torch.nn.functional.one_hot(
                                 labels, N)) ** 2).sum(1).mean()))
    return scores
