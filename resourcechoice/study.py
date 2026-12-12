import random
import sys
from pathlib import Path
from autoresearch.runner import read, save
from lineage.engine import Lineage, Policy
from lineage.smollm import SmolLM, torch
from .material import lessons
from .prepare import PARENT, SEEDS
from .runtime import run


def develop(line, seed, root, key):
    torch.manual_seed(seed)
    rows = list(enumerate(lessons()))
    random.Random(seed).shuffle(rows)
    ids = []
    attempts = root / (key + "-practice.json")
    if not attempts.exists():
        generated = []
        for i, (q, target, _, _) in rows[:3]:
            turn = line.backend.respond(line.store.checkpoint(PARENT), [dict(role="user", content=q)], 24)
            generated.append(dict(index=i, prompt=q, turn=turn, reference=target,
                                  exact=turn["text"].strip() == target))
        save(attempts, generated)
    corrections = {x["index"] for x in read(attempts) if not x["exact"]}
    for i, (q, target, dev, expected) in rows:
        name = f"mc01-{i}"
        ids.append(name)
        line.remember(dict(id=name, verified=True, question=q, answer=target,
                           source="MC01 curated " + ("correction" if i in corrections else "demonstration"),
                           response_mode="format_test",
                           probe=dict(question=dev, expected=[expected], response_mode="format_test")))
    candidate = line.cycle("mc01", ids, Policy(), dict(steps=72, learning_rate=.0003),
                           expected_parent=PARENT)
    if "evaluation" not in candidate:
        raise ValueError(candidate["status"])


def test(model, root):
    from .held import TEST
    choices = read(Path("research/MC-01-choices.json"))
    for key, choice in choices.items():
        store = Lineage(Path("organisms") / key, model).store
        for label, sha in [("parent", PARENT), (key, choice["checkpoint"])]:
            path = root / (label + ".json")
            if path.exists():
                continue
            checkpoint = store.checkpoint(sha)
            model.validate(checkpoint)
            def generate(prompt):
                return model.respond(checkpoint, [dict(role="user", content=prompt)], 24)
            results = []
            for _, question, _, _ in TEST:
                on = run(generate, question)
                off = run(lambda p: on["turns"][0].copy(), question, False)
                results.append(dict(on=on, off=off))
            chat = [generate(q) for q in ("Greet a new neighbor.", "Suggest a name for a pet bird.")]
            save(path, dict(checkpoint=sha, results=results, chat=chat))


if __name__ == "__main__":
    root, phase = Path(sys.argv[1]), sys.argv[2]
    if phase == "dev":
        model = SmolLM()
        for key, seed in SEEDS.items():
            develop(Lineage(Path("organisms") / key, model), seed, root, key)
    elif phase == "test":
        test(SmolLM(), root)
    else:
        raise ValueError("No refitting of individual histories")
