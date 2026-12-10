import unittest
from unittest.mock import patch
import torch
from internal.fit import Network
from plasticity.task import (Episode, change, trials, features, adapt, evaluate,
                             ACTIONS, CFG, KINDS, STRESS)
from plasticity.choose import Selector
from replication.score import oracle


class PlasticityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.source = Network(81, "fixed").state_dict()

    def test_rank_constraint_and_restoration(self):
        h = torch.randn(70, 512)
        for kind in (*KINDS, STRESS):
            link, labels = change(81, kind)
            net = Episode(81, self.source, link, "full")
            expected = int(kind[5:]) if kind.startswith("width") else 16
            self.assertEqual(int(torch.linalg.matrix_rank(net.transmit(h))), expected)
            self.assertEqual(labels.unique().numel(), 12)
            if kind == "renamed":
                self.assertFalse((labels == torch.arange(12)).any())
            original = {k:v.clone() for k,v in net.state_dict().items()}
            result = evaluate(net, 81, labels)
            self.assertEqual(result["n"], 24)
            self.assertIs(net.link, link)
            for k,v in net.state_dict().items():
                self.assertTrue(torch.equal(original[k], v))

    def test_bits_and_separation(self):
        rows = oracle(81)[1]["seen"]
        y = {tuple(r[:3]): r[3] for r in rows.tolist()}
        labels = change(81, "renamed")[1]
        for x, group, answer in trials(81, labels):
            self.assertTrue((x[:, 1] <= 4).all())
            truth = torch.tensor([y[tuple(t)] for t in x.tolist()])
            self.assertTrue(torch.equal(group.gather(1, labels[truth, None]), answer))

    def test_measurement_and_masks(self):
        link, labels = change(81, "width4")
        data = trials(81, labels)
        probe = Episode(81, self.source, link, "full")
        x = features(probe, data)
        self.assertEqual(len(x), 13)
        self.assertTrue(all(p.grad is None for p in probe.parameters()))
        self.assertTrue(all(torch.equal(v, self.source[k]) for k,v in probe.state_dict().items()))
        policy = Selector(torch.randn(5, len(x)))
        for arm in ACTIONS:
            net = Episode(81, self.source, link, arm)
            self.assertLessEqual(net.count + sum(p.numel() for p in policy.state_dict().values()), 1_100_000)
            before = {k:v.clone() for k,v in net.state_dict().items()}
            adapt(net, arm, data[:3])
            for k,p in net.named_parameters():
                self.assertEqual(p.requires_grad, not torch.equal(before[k], p), k)

    def test_unchanged_scores_and_split_sizes(self):
        link, labels = change(81, "unchanged")
        net = Episode(81, self.source, link, "freeze")
        for s, n in ((301,120),(401,24)):
            out = evaluate(net, s, labels)
            self.assertEqual(out["n"], n)
            self.assertEqual(out["current"], out["retained"])
