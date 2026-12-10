"""H4-I02: distinguish restoring original directions from changing them."""
import json
import sys
import time
from pathlib import Path
import torch
from .fit import CFG, SEEDS, Network, identity
from replication.score import oracle, paired


@torch.inference_mode()
def check(folder, seed, arm):
    t = time.perf_counter()
    state = torch.load(folder / f"{seed}-{arm}.pt", weights_only=True)
    if state["key"] != (identity(), seed, arm) or state["step"] != CFG["steps"]:
        raise ValueError("Unexpected checkpoint")
    net = Network(seed, arm).eval()
    net.load_state_dict(state["model"])
    init = Network(seed, "fixed")
    other = Network(seed+1000, "fixed")
    x, a, b, y = oracle(seed)[1]["novel"].unbind(1)
    h = net.first(x, a)
    pred = {k: net.last(m.transmit(h), b).argmax(1)
            for k, m in (("trained", net), ("original", init), ("other", other))}
    out = {k: int((p == y).sum()) for k, p in pred.items()}
    for k in ("original", "other"):
        out[k+"_flips"] = int((pred[k] != pred["trained"]).sum())
    for k in ("down", "up"):
        p, q = getattr(net, k), getattr(init, k)
        out[k+"_distance"] = float((p-q).norm()/q.norm())
        assert (out[k+"_distance"] > 0) == (arm == "learned")
    out["seconds"] = time.perf_counter()-t
    return out


def main(folder):
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    records = json.loads((folder / "results.json").read_text())["runs"]
    out = {}
    for arm in ("learned", "fixed"):
        runs = [dict(seed=s, **check(folder, s, arm)) for s in SEEDS]
        for r, old in zip(runs, records, strict=True):
            assert r["seed"] == old["seed"]
            assert r["trained"] == old[arm]["correct"]["novel"]
            assert r["original"] == (old["reset"] if arm == "learned" else r["trained"])
        out[arm] = dict(runs=runs, contrast=paired([(r["original"]-r["other"])/72 for r in runs]))
        print(arm, out[arm]["contrast"], {k: sum(r[k] for r in runs) for k in runs[0]})
    (folder / "replacement.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
