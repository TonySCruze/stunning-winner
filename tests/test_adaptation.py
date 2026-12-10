import unittest
from unittest.mock import patch
import torch
from internal.fit import Network
from adaptation.fit import GROUPS, Variant, stream, train_rows, adapt, SPEC
from replication.score import oracle


class AdaptationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.seed = 83
        cls.source = Network(cls.seed, "fixed").state_dict()

    def test_split(self):
        x = train_rows()
        allowed = oracle(self.seed)[1]["seen"]
        self.assertEqual(x.shape, (240, 3))
        self.assertEqual(set(map(tuple, x.tolist())),
                         set(map(tuple, allowed[allowed[:, 1] < 5, :3].tolist())))
        for (inputs, group, bit), second in zip(stream(83), stream(83)):
            self.assertTrue((inputs[:, 1] < 5).all())
            self.assertTrue((group.sum(1) == 6).all())
            self.assertTrue(bit.dtype == torch.bool and bit.shape == (96, 1))
            for left, right in zip((inputs, group, bit), second):
                self.assertTrue(torch.equal(left, right))

    def test_initial_and_trainable(self):
        x = train_rows()[:12]
        with torch.no_grad():
            damaged = Variant(self.seed, self.source, "damaged")
            for arm, groups in GROUPS.items():
                net = Variant(self.seed, self.source, arm)
                torch.testing.assert_close(net(x), damaged(x))
                self.assertLessEqual(net.count, 1_100_000)
                actual = {k.split(".")[0] for k, p in net.named_parameters() if p.requires_grad}
                self.assertEqual(actual, set(groups))
                if arm in ("before", "after", "down", "up"):
                    self.assertEqual(sum(p.numel() for p in net.parameters() if p.requires_grad), 8192)
            intact = Variant(self.seed, self.source, "intact")
            torch.testing.assert_close(intact(x), Network(self.seed, "fixed")(x))
            self.assertFalse(torch.equal(intact(x), damaged(x)))

    def test_selective_updates(self):
        with patch.dict(SPEC, steps=3):
            for arm in GROUPS:
                net = Variant(self.seed, self.source, arm)
                orig = {k: v.clone() for k, v in net.state_dict().items()}
                updates, _ = adapt(net, self.seed)
                changed = {k for k, p in net.named_parameters() if not torch.equal(p, orig[k])}
                self.assertEqual(changed, set(updates), arm)
                restored = Variant(self.seed, self.source, arm)
                restored.load_state_dict(updates, strict=False)
                for k, v in net.state_dict().items():
                    self.assertTrue(torch.equal(v, restored.state_dict()[k]))
