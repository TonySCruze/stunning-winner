"""Partial-feedback fits. No evaluation imports."""
import hashlib
import json
import platform
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

from evomind.lab import digest, save
from evomind.models import Predictor
from evomind.world import world

ARMS = ("staged", "norm", "fixed", "learned")
SEEDS = list(range(201, 211))
CFG = dict(id="H4-I01", capacity=1_100_000, steps=480, batch=128,
           rate=.001, width=16, threads=2, interval=120, seeds=SEEDS)


def identity():
    return dict(config=CFG, pilot=digest(), torch=str(torch.__version__),
                python=platform.python_version(), device="cpu",
                fit=hashlib.sha256(Path(__file__).read_text().encode()).hexdigest())


def episodes():
    return torch.tensor([(x, a, b) for a in range(1, 7) for b in range(1, 7)
                         if a+b != 7 for x in range(12)])


class Environment:
    def __init__(self, seed):
        self._table = torch.tensor(world(seed))

    def answer(self, inputs, group):
        x, a, b = inputs.unbind(1)
        return group.gather(1, self._table[b, self._table[a, x]][:, None])


def sample(data, gen):
    x = data[torch.randint(len(data), (CFG["batch"],), generator=gen)]
    group = torch.rand(len(x), 12, generator=gen).argsort(dim=1) < 6
    return x, group


def objective(logits, group, answer):
    compatible = logits.masked_fill(group != answer, -torch.inf)
    return (logits.logsumexp(1) - compatible.logsumexp(1)).mean()


class Network(Predictor):
    def __init__(self, seed, kind):
        if kind not in ARMS:
            raise ValueError(kind)
        torch.manual_seed(seed)
        super().__init__("staged", CFG["capacity"])
        self.kind = kind
        if kind in ("learned", "fixed"):
            q = torch.linalg.qr(torch.randn(512, CFG["width"]), mode="reduced").Q
            self.down = nn.Parameter(q.contiguous(), requires_grad=kind == "learned")
            self.up = nn.Parameter(q.T.contiguous().clone(), requires_grad=kind == "learned")
        self.count = sum(p.numel() for p in self.parameters())
        if self.count > CFG["capacity"]:
            raise ValueError("Capacity exceeded")

    def first(self, x, a):
        h = self.location(x) + self.action(a)
        return h + self.block(h)

    def transmit(self, h):
        if self.kind == "staged":
            return h
        if self.kind in ("learned", "fixed"):
            h = (h @ self.down) @ self.up
        return F.normalize(h, dim=-1) * (512 ** .5)

    def last(self, h, b):
        z = h + self.position(self.action(b))
        return self.readout(z + self.block(z))

    def forward(self, inputs):
        x, a, b = inputs.unbind(1)
        return self.last(self.transmit(self.first(x, a)), b)


def fit(job):
    folder, seed, arm = job
    torch.set_num_threads(CFG["threads"])
    torch.use_deterministic_algorithms(True)
    path = folder / f"{seed}-{arm}.pt"
    data, env = episodes(), Environment(seed)
    net = Network(seed, arm)
    opt = torch.optim.AdamW(net.parameters(), lr=CFG["rate"])
    gen = torch.Generator().manual_seed(50000 + seed)
    key = (identity(), seed, arm)
    elapsed, start = 0., 0
    if path.exists():
        old = torch.load(path, weights_only=True)
        if old["key"] != key:
            raise ValueError("Incompatible checkpoint")
        net.load_state_dict(old["model"])
        opt.load_state_dict(old["optimizer"])
        gen.set_state(old["generator"])
        start, elapsed = old["step"], old["seconds"]
    clock = time.perf_counter()
    for step in range(start+1, CFG["steps"]+1):
        x, group = sample(data, gen)
        answer = env.answer(x, group)
        opt.zero_grad(set_to_none=True)
        loss = objective(net(x), group, answer)
        if not torch.isfinite(loss):
            raise ArithmeticError("Nonfinite loss")
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
        opt.step()
        if step % CFG["interval"] == 0:
            elapsed += time.perf_counter() - clock
            save(path, dict(key=key, step=step, seconds=elapsed, model=net.state_dict(),
                            optimizer=opt.state_dict(), generator=gen.get_state()))
            clock = time.perf_counter()
    return seed, arm


def main(folder):
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [(folder, s, arm) for i, s in enumerate(SEEDS)
            for arm in ARMS[i % 4:] + ARMS[:i % 4]]
    with ProcessPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(fit, j) for j in jobs]
        for job, result in zip(jobs, futures):
            try:
                print("Complete", result.result(), flush=True)
            except Exception as exc:
                with (folder / "errors.jsonl").open("a") as f:
                    f.write(json.dumps([*job[1:], repr(exc)]) + "\n")
                raise


if __name__ == "__main__":
    main(Path(sys.argv[1]))
