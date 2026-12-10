import torch
from torch import nn
from .world import N, K


class Predictor(nn.Module):
    """Only the timing of the second action differs between arms."""
    def __init__(self, arm, capacity):
        super().__init__()
        if arm not in ("joint", "staged"):
            raise ValueError(arm)
        self.arm = arm
        d = 512
        self.location = nn.Embedding(N, d)
        self.action = nn.Embedding(K + 1, d, padding_idx=0)
        self.position = nn.Linear(d, d, bias=False)
        self.block = nn.Sequential(nn.LayerNorm(d), nn.Linear(d, 768),
                                   nn.GELU(), nn.Linear(768, d))
        self.readout = nn.Linear(d, N)
        self.count = sum(p.numel() for p in self.parameters())
        if not 1_000_000 <= self.count <= capacity <= 3_000_000:
            raise ValueError(f"Capacity violation: {self.count} / {capacity}")

    def forward(self, inputs):
        x, a, b = inputs.unbind(1)
        h = self.location(x) + self.action(a)
        second = self.position(self.action(b))
        if self.arm == "joint":
            h = h + second
        h = h + self.block(h)
        if self.arm == "staged":
            h = h + second
        return self.readout(h + self.block(h))
