import unittest

import torch

from combined.task import setup, trials as prior_trials
from hindsight.config import ARMS, TOTAL_SCALARS
from hindsight.task import Model, ReplayBuffer, trials
from internal.fit import Network


class HindsightTests(unittest.TestCase):
    def test_trials_match_previous_stream_and_binary_observation(self):
        exact = list(trials(701))
        binary = list(trials(701, binary=True))
        _, old = prior_trials(701, 'ID')
        self.assertEqual(len(exact), 40)
        for (x, y), (bx, group, bit), (px, pg, pb) in zip(exact, binary, old, strict=True):
            self.assertTrue(torch.equal(x, bx) and torch.equal(x, px))
            self.assertTrue(torch.equal(group, pg) and torch.equal(bit, pb))
            self.assertTrue(torch.equal(group.gather(1, y[:, None]), bit))
            self.assertTrue(bool(((x[:, 1] <= 4) & (x[:, 1] + x[:, 2] != 7)).all()))

    def test_replay_uses_only_prior_events_and_controls_repeat_current(self):
        for arm in ('combined', 'binary-combined', 'adaptor-only'):
            history = []
            buffer = ReplayBuffer(701, arm)
            for i, current in enumerate(trials(701, binary=arm == 'binary-combined')):
                second, ids, earlier = buffer.draw(current)
                if i and arm != 'adaptor-only':
                    self.assertEqual(len(ids), 64)
                    self.assertTrue(bool((ids < i * 64).all()))
                    for actual, column in zip(second, zip(*history, strict=True), strict=True):
                        self.assertTrue(torch.equal(actual, torch.cat(column)[ids]))
                else:
                    self.assertEqual(len(ids), 0)
                    self.assertTrue(all(torch.equal(a, b) for a, b in zip(current, second, strict=True)))
                history.append(current)
                buffer.append(current, torch.zeros(64, dtype=torch.long))

    def test_all_arms_preserve_original_route_and_capacity(self):
        source = Network(701, 'fixed').state_dict()
        _, _, link = setup(701, 'ID')
        inputs = torch.tensor([[0, 5, 2], [7, 6, 1]])
        reference = Network(701, 'fixed')
        reference.load_state_dict(source)
        for arm in ARMS:
            net = Model(701, source, link, arm)
            self.assertEqual(net.count, TOTAL_SCALARS)
            self.assertTrue(torch.equal(net(inputs, cue=False), reference(inputs)))
            self.assertEqual(sum(p.numel() for p in net.parameters() if p.requires_grad),
                             14348 if arm in ('combined', 'adaptor-only', 'binary-combined') else 6156)


if __name__ == '__main__':
    unittest.main()
