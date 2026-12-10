"""H4-X01: retain only the estimated destination span."""
import json
import sys
import time
from pathlib import Path

import torch
from .fit import build, identity, CFG
from .score import oracle, encode, finish, REVERSE, paired


@torch.inference_mode()
def probe(net, moves):
    counts = dict(intact=0, projected=0, shifted=0, rescued=0, lost=0)
    x = torch.arange(12)
    for a, b in enumerate(REVERSE, 1):
        donors = [j for j in range(1, 7) if j != a]
        centroids = torch.stack([encode(net, moves[j].argsort(), torch.full_like(x, j))
                                 for j in donors]).mean(0)
        mu = centroids.mean(0)
        q = torch.linalg.qr((centroids[:-1] - mu).T.double(), mode="reduced").Q.float()
        h = encode(net, x, torch.full_like(x, a))
        predictions = {"intact": finish(net, h, b).argmax(1)}
        for name, basis in (("projected", q), ("shifted", q.roll(137, 0))):
            projected = mu + ((h - mu) @ basis) @ basis.T
            predictions[name] = finish(net, projected, b).argmax(1)
        labels = moves[b, moves[a]]
        hits = {k: v == labels for k, v in predictions.items()}
        for key, hit in hits.items():
            counts[key] += int(hit.sum())
        counts["rescued"] += int((hits["projected"] & ~hits["intact"]).sum())
        counts["lost"] += int((~hits["projected"] & hits["intact"]).sum())
    return counts


def main(folder):
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    runs = []
    for seed in CFG["seeds"]:
        state = torch.load(folder / f"{seed}-staged.pt", weights_only=True)
        if state["key"] != (identity(), seed, "staged") or state["step"] != 220:
            raise ValueError("Wrong checkpoint")
        net = build(seed, "staged").eval()
        net.load_state_dict(state["model"])
        t = time.perf_counter()
        counts = probe(net, oracle(seed)[0])
        runs.append(dict(seed=seed, **counts, seconds=time.perf_counter()-t))
    totals = {k: sum(r[k] for r in runs) for k in counts}
    contrast = paired([(r["projected"]-r["shifted"])/72 for r in runs])
    report = dict(runs=runs, totals=totals, projected_minus_shifted=contrast,
                  passed=totals["projected"] >= .9*totals["intact"] and contrast["low"] > 0)
    print(report)
    (folder / "projection.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
