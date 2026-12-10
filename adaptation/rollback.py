"""Counterfactual evaluation only. Restore pre-adaptation components."""
import json
import sys
import time
from pathlib import Path

import torch
from replication.score import paired
from .fit import BACKBONE, CHANNEL, WORLDS, Variant, filehash, key, load_parent
from .score import splits, restore

PARTS = (*BACKBONE, *CHANNEL, "first_block", "second_block")


def hybrid(net, old, x, part):
    start, a, b = x.unbind(1)
    first = old if part == "first_block" else net
    second = old if part == "second_block" else net
    h = net.location(start) + net.action(a)
    z = net.transmit(h + first.block(h)) + net.position(net.action(b))
    return net.readout(z + second.block(z))


@torch.no_grad()
def rollback(folder, seed, original):
    start = time.perf_counter()
    source, parent, _ = load_parent(folder, seed)
    old = Variant(seed, source, "damaged").eval()
    net = Variant(seed, source, "full").eval()
    path = folder/f"{seed}-adapt-full.pt"
    state = torch.load(path, weights_only=True)
    if state["key"] != key(seed, "full", parent) or original["full"]["sha256"] != filehash(path):
        raise ValueError("Full checkpoint changed")
    restore(net, state["weights"])
    rows = splits(seed)[1]["novel"]
    inputs, labels = rows[:, :3], rows[:, 3]
    mask = inputs[:, 1] >= 5
    def score(logits):
        matched = logits.argmax(1) == labels
        return dict(primary=int(matched[mask].sum()), novel=int(matched.sum()))
    out = dict(seed=seed, full=score(net(inputs)))
    assert all(out["full"][k] == original["full"]["correct"][k] for k in out["full"])
    torch.testing.assert_close(hybrid(net, old, inputs, "none"), net(inputs))
    for part in PARTS:
        if part.endswith("_block"):
            prediction = hybrid(net, old, inputs, part)
        else:
            selected = {k: p for k, p in old.state_dict().items() if k.split(".")[0] == part}
            prediction = torch.func.functional_call(net, selected, (inputs,))
        out[part] = score(prediction)
    assert score(net(inputs)) == out["full"]
    out["seconds"] = time.perf_counter()-start
    return out


def main(folder):
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    raw = json.loads((folder/"results.json").read_text())["runs"]
    if [r["seed"] for r in raw] != WORLDS:
        raise ValueError("Incomplete worlds")
    runs = [rollback(folder, r["seed"], r) for r in raw]
    summary = {part: {k: paired([(r["full"][k]-r[part][k])/n for r in runs])
                      for k, n in (("primary", 24), ("novel", 72))} for part in PARTS}
    (folder/"rollback.json").write_text(json.dumps(dict(summary=summary, runs=runs), indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
