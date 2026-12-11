"""Changed-context fitting with online outcome observations and matched updates."""
from copy import deepcopy
import hashlib
import time

import torch
from torch.nn import functional as F

from adaptation.fit import side, train_rows
from combined.task import setup
from internal.fit import objective
from plasticity.task import Episode

from .config import ADAPTOR, ARMS, BATCH, REPLAY, STEPS, TOTAL_SCALARS


class Model(Episode):
    def __init__(self, seed, source, link, arm):
        super().__init__(seed, source, link, 'freeze')
        if arm not in ARMS:
            raise ValueError(f'Invalid arm {arm}')
        self.adaptor = side(seed)
        self.use_adaptor = arm in ADAPTOR
        self.adaptor.requires_grad_(self.use_adaptor)
        self.changed_readout = deepcopy(self.readout).requires_grad_(True)
        self.count = sum(p.numel() for p in self.parameters())
        if self.count != TOTAL_SCALARS:
            raise ValueError('Unexpected resident capacity')

    def forward(self, inputs, cue=True):
        if not cue:
            return super().forward(inputs)
        x, a, b = inputs.unbind(1)
        z = self.transmit(self.first(x, a))
        if self.use_adaptor:
            z = z + self.adaptor(z)
        z = z + self.position(self.action(b))
        return self.changed_readout(z + self.block(z))


def trials(seed, binary=False):
    """Reproduce P05 stimuli and expose only the observations allowed by the arm."""
    obs, table, _ = setup(seed, 'ID')
    generator = torch.Generator().manual_seed(190000 + seed)
    pool = train_rows()
    for _ in range(STEPS):
        x, a, b = pool[torch.randint(len(pool), (BATCH,), generator=generator)].unbind(1)
        group = torch.rand(BATCH, 12, generator=generator).argsort(1) < 6
        inputs = torch.stack((obs[x], a, b), dim=1)
        if bool(((a > 4) | (a + b == 7)).any()):
            raise ValueError('Holdout entered adaptation')
        destination = table[b, table[a, x]]
        if binary:
            yield inputs, group, group.gather(1, destination[:, None])
        else:
            yield inputs, destination


class ReplayBuffer:
    """Keep earlier completed trials with their observed feedback and predictions."""
    def __init__(self, seed, arm):
        if arm not in ARMS:
            raise ValueError(f'Invalid arm {arm}')
        self.enabled = arm in REPLAY
        self.generator = torch.Generator().manual_seed(260000 + seed)
        self.history = []
        self.payload_bytes = 0

    def draw(self, current):
        if not self.history:
            return current, torch.empty(0, dtype=torch.long), None
        ids = torch.randint(len(self.history)*BATCH, (BATCH,), generator=self.generator)
        *replay, prediction = (torch.cat(column)[ids] for column in zip(*self.history, strict=True))
        return tuple(replay), ids, prediction

    def append(self, current, prediction):
        if self.enabled:
            record = (*current, prediction)
            self.history.append(record)
            self.payload_bytes += sum(tensor.numel()*tensor.element_size() for tensor in record)


def update_digest(digest, tensors):
    for tensor in tensors:
        digest.update(tensor.detach().contiguous().numpy().tobytes())


def adapt(model, seed, arm, rate):
    active = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(active, lr=rate)
    initial_adaptor = [p.detach().clone() for p in model.adaptor.parameters()] if arm not in ADAPTOR else []
    online, followup, prediction_trace = (hashlib.sha256() for _ in range(3))
    seen, buffer = set(), ReplayBuffer(seed, arm)

    def step(inputs, *feedback):
        optimizer.zero_grad(set_to_none=True)
        logits = model(inputs)
        loss = objective(logits, *feedback) if arm == 'binary-combined' else F.cross_entropy(logits, *feedback)
        if not torch.isfinite(loss):
            raise ArithmeticError('Nonfinite H4-P06 objective')
        loss.backward()
        torch.nn.utils.clip_grad_norm_(active, 1., error_if_nonfinite=True)
        optimizer.step()
        return logits.detach().argmax(1)

    start = time.perf_counter()
    for current in trials(seed, binary=arm == 'binary-combined'):
        prediction = step(*current)
        replay, ids, earlier = buffer.draw(current)
        step(*replay)
        buffer.append(current, prediction)
        seen.update(map(tuple, current[0].tolist()))
        update_digest(online, current)
        update_digest(followup, (*replay, ids))
        update_digest(prediction_trace, (prediction,))
        if buffer.enabled:
            update_digest(prediction_trace, (prediction if earlier is None else earlier,))
    if initial_adaptor and any(not torch.equal(old, new) for old, new in zip(
            initial_adaptor, model.adaptor.parameters(), strict=True)):
        raise ValueError('Disabled adaptor changed')
    model_hash = hashlib.sha256()
    update_digest(model_hash, model.parameters())
    return dict(seconds=time.perf_counter()-start, sha256=model_hash.hexdigest(),
                resident=model.count, trainable=sum(p.numel() for p in active),
                updates=2*STEPS, new_trials=STEPS*BATCH, distinct_exposed=len(seen),
                online_sha256=online.hexdigest(), followup_sha256=followup.hexdigest(),
                prediction_sha256=prediction_trace.hexdigest(),
                replay_buffer_bytes=buffer.payload_bytes)
