"""Train all arms without constructing test labels."""
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

import torch
from torch import nn

from evomind.models import Predictor
from evomind.world import world
from evomind.lab import save, digest

CFG = json.loads(Path("configs/pilot.json").read_text())
CFG.update(protocol="H4-R01", seeds=list(range(101, 111)))
ARMS = ("joint", "staged", "untied")


class Untied(Predictor):
    def __init__(self):
        super().__init__("joint", CFG["capacity"])
        del self.block
        self.blocks = nn.ModuleList([
            nn.Sequential(nn.LayerNorm(512), nn.Linear(512, 383),
                          nn.GELU(), nn.Linear(383, 512)) for _ in range(2)])
        self.count = sum(p.numel() for p in self.parameters())
        assert 1_000_000 <= self.count <= CFG["capacity"]

    def forward(self, inputs):
        x, a, b = inputs.unbind(1)
        h = self.location(x) + self.action(a) + self.position(self.action(b))
        for block in self.blocks:
            h = h + block(h)
        return self.readout(h)


def build(seed, arm):
    torch.manual_seed(seed)
    return Untied() if arm == "untied" else Predictor(arm, CFG["capacity"])


def training(seed):
    table = world(seed)
    return torch.tensor([(x, a, b, table[b][table[a][x]])
                         for b in range(7) for a in range(1, 7)
                         if a + b != 7 for x in range(12)])


def identity():
    return dict(config=CFG, pilot=digest(), torch=str(torch.__version__),
                python=platform.python_version(), device="cpu",
                fit=hashlib.sha256(Path(__file__).read_text().encode()).hexdigest())


def fit(folder, seed, arm):
    path = folder / f"{seed}-{arm}.pt"
    data = training(seed)
    net = build(seed, arm)
    opt = torch.optim.AdamW(net.parameters(), lr=CFG["learning_rate"])
    # Independent sampler so additional layers cannot change the examples.
    gen = torch.Generator().manual_seed(10000 + seed)
    key = (identity(), seed, arm)
    start, elapsed = 0, 0.
    if path.exists():
        old = torch.load(path, weights_only=True)
        if old["key"] != key:
            raise ValueError("Incompatible checkpoint")
        net.load_state_dict(old["model"])
        opt.load_state_dict(old["optimizer"])
        gen.set_state(old["generator"])
        start, elapsed = old["step"], old["seconds"]
    clock = time.perf_counter()
    for step in range(start + 1, CFG["primitive_steps"] + CFG["mixed_steps"] + 1):
        size = 72 if step <= CFG["primitive_steps"] else len(data)
        batch = data[torch.randint(size, (CFG["batch"],), generator=gen)]
        opt.zero_grad(set_to_none=True)
        loss = nn.functional.cross_entropy(net(batch[:, :3]), batch[:, 3])
        if not torch.isfinite(loss):
            raise ArithmeticError("Nonfinite training loss")
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
        opt.step()
        if step % CFG["checkpoint_interval"] == 0 or step == CFG["primitive_steps"] + CFG["mixed_steps"]:
            elapsed += time.perf_counter() - clock
            save(path, dict(key=key, step=step, seconds=elapsed, model=net.state_dict(),
                            optimizer=opt.state_dict(), generator=gen.get_state()))
            clock = time.perf_counter()


def main(folder):
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    folder.mkdir(parents=True, exist_ok=True)
    for i, seed in enumerate(CFG["seeds"]):
        for arm in (ARMS if i % 2 == 0 else ARMS[::-1]):
            try:
                fit(folder, seed, arm)
            except Exception as exc:
                with (folder / "failures.jsonl").open("a") as f:
                    f.write(json.dumps([seed, arm, repr(exc)]) + "\n")
                raise
        print("Completed world", seed, flush=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
