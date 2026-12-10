"""Two externally selectable routes sharing the transformation and channel."""
from copy import deepcopy
import torch
from internal.fit import objective
from plasticity.task import Episode


class Routes(Episode):
    def __init__(self, seed, source, link):
        super().__init__(seed, source, link, "freeze")
        self.new = torch.nn.ModuleDict({k: deepcopy(getattr(self, k))
                                        for k in ("location", "action", "readout")})
        self.new.requires_grad_(True)
        self.count = sum(p.numel() for p in self.parameters())
        if self.count != 1099032:
            raise ValueError("Capacity changed")

    def forward(self, inputs, cue=True):
        if not cue:
            return super().forward(inputs)
        x, a, b = inputs.unbind(1)
        h = self.new["location"](x) + self.new["action"](a)
        z = self.transmit(h + self.block(h)) + self.position(self.new["action"](b))
        return self.new["readout"](z + self.block(z))


def train(net, batches, rate):
    params = list(net.new.parameters())
    opt = torch.optim.AdamW(params, lr=rate)
    for x, group, bit in batches:
        opt.zero_grad(set_to_none=True)
        loss = objective(net(x), group, bit)
        if not torch.isfinite(loss):
            raise ArithmeticError("Invalid loss")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(params, 1., error_if_nonfinite=True)
        opt.step()
