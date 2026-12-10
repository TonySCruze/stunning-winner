"""Score immutable parent and child checkpoints after adaptation."""
import json
import statistics
import sys
import time
from pathlib import Path

import torch

from internal.score import decode
from replication.score import oracle, paired
from .fit import GROUPS, SPEC, WORLDS, Variant, filehash, key, load_parent, train_rows

ARMS = ("intact", "damaged", *GROUPS)
SIZES = dict(primary=24, other=48, novel=72, eligible=240, retained=120)


def splits(seed):
    moves, rows = oracle(seed)
    n, s = rows["novel"], rows["seen"]
    data = dict(primary=n[n[:, 1] >= 5], other=n[n[:, 1] < 5], novel=n,
                eligible=s[s[:, 1] < 5], retained=s[s[:, 1] >= 5])
    if {k: len(v) for k, v in data.items()} != SIZES:
        raise ValueError("Split sizes differ")
    if set(map(tuple, data["eligible"][:, :3].tolist())) != set(map(tuple, train_rows().tolist())):
        raise ValueError("Adaptation split mismatch")
    return moves, data


def hits(net, rows):
    out = net(rows[:, :3])
    if not torch.isfinite(out).all():
        raise ArithmeticError("Nonfinite prediction")
    return int((out.argmax(1) == rows[:, 3]).sum())


def restore(net, state):
    params = dict(net.named_parameters())
    expected = {k for k, p in params.items() if p.requires_grad}
    if set(state) != expected:
        raise ValueError("Updated tensors disagree with freeze mask")
    norm2 = {}
    for k, v in state.items():
        name = k.split(".")[0]
        norm2[name] = norm2.get(name, 0.) + float((v-params[k]).double().square().sum())
    net.load_state_dict(state, strict=False)
    return {k: v**.5 for k, v in norm2.items()}


@torch.no_grad()
def score(folder, seed):
    source, parent, seconds = load_parent(folder, seed)
    moves, data = splits(seed)
    starts = moves[1:].argsort(1)
    actions = torch.arange(1, 7)[:, None].expand_as(starts)
    row = dict(seed=seed, parent_sha256=parent, pretrain_seconds=seconds,
               parent_bytes=(folder/f"{seed}-fixed.pt").stat().st_size)
    for arm in ARMS:
        net = Variant(seed, source, arm).eval()
        record = dict(total=net.count, trainable=sum(p.numel() for p in net.parameters()
                                                    if p.requires_grad))
        if arm in GROUPS:
            path = folder/f"{seed}-adapt-{arm}.pt"
            state = torch.load(path, weights_only=True, map_location="cpu")
            if state["key"] != key(seed, arm, parent) or not state["frozen_verified"]:
                raise ValueError("Unverified adaptation")
            record.update(displacement=restore(net, state["weights"]), seconds=state["seconds"],
                          sha256=filehash(path), bytes=path.stat().st_size)
        start = time.perf_counter()
        record["correct"] = {k: hits(net, v) for k, v in data.items()}
        h = net.first(starts, actions)
        record["pre"] = decode(h)
        record["post"] = decode(net.transmit(h))
        net.down.copy_(source["down"])
        net.up.copy_(source["up"])
        record["original_channel"] = {k: hits(net, v) for k, v in data.items()}
        record["score_seconds"] = time.perf_counter() - start
        row[arm] = record
    return row


def summary(runs):
    if [r["seed"] for r in runs] != WORLDS:
        raise ValueError("Incomplete study")
    def compare(left, right):
        return paired([(r[left]["correct"]["primary"]-r[right]["correct"]["primary"])/24
                       for r in runs])
    means = {}
    for arm in ARMS:
        m = {k: statistics.mean(r[arm]["correct"][k]/n for r in runs)
             for k, n in SIZES.items()}
        for field in ("pre", "post"):
            m[field] = statistics.mean(r[arm][field] for r in runs)
        m["reinserted"] = statistics.mean(r[arm]["original_channel"]["primary"]/24 for r in runs)
        m["gain"] = compare(arm, "damaged")
        m["recovered"] = m["primary"] >= .9 * (means.get("intact", m)["primary"])
        means[arm] = m
    native = compare("up", "down")
    adapters = compare("after", "before")
    primary = native["low"] > 0 and means["up"]["gain"]["low"] > 0
    return dict(arms=means, output_minus_input=native, after_minus_before=adapters,
                primary_supported=primary, general_supported=primary and adapters["low"] > 0
                and means["after"]["gain"]["low"] > 0)


def main(folder):
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    if not all((folder/f"{s}-adapt-{a}.pt").exists() for s in WORLDS for a in GROUPS):
        raise ValueError("Missing adaptation checkpoints")
    runs = [score(folder, seed) for seed in WORLDS]
    report = dict(spec=SPEC, torch=str(torch.__version__), scorer=filehash(Path(__file__)),
                  fit=filehash(Path(__file__).with_name("fit.py")), summary=summary(runs), runs=runs)
    (folder/"results.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    print(json.dumps({k: v for k, v in report["summary"].items() if k != "arms"}))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
