"""Replay only the committed choices without evaluating alternative actions."""
import json
import sys
from pathlib import Path

from .study import settings, diagnostics
from .task import TEST, KINDS, STRESS, parent, change, trials, run_arm


def verify(folder):
    settings()
    choices = json.loads(Path("research/H4-P02-choices.json").read_text())["choices"]
    for seed in TEST:
        source, digest, _ = parent(folder, seed)
        for kind in (*KINDS, STRESS):
            item = choices[f"{seed}-{kind}"]
            if item["parent"] != digest or diagnostics(seed, source, kind)[0] != item["features"]:
                raise ValueError("Different input or parent")
            link, labels = change(seed, kind)
            action = item["action"]
            actual = run_arm(seed, source, link, labels, action, trials(seed, labels))
            expected = json.loads((folder/f"{seed}-{kind}.json").read_text())["results"][action]
            for record in (actual, expected):
                record.pop("seconds")
            if actual != expected:
                raise ValueError((seed, kind, "Replay disagreement"))
        print("Verified", seed, flush=True)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
