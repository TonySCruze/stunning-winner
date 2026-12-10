import unittest
import torch
from combined.task import trials, setup
from contextual.choose import choose
from contextual.evaluate import counts, cases
from contextual.prepare import DEV, RATES
from contextual.task import Routes, train
from internal.fit import Network


class ContextTests(unittest.TestCase):
    def test_matrix_alignment_and_split(self):
        for seed in (31, 501):
            inputs, y, old = cases(seed)
            obs, table, _ = setup(seed, "ID")
            self.assertEqual(len(inputs), 120 if seed == 501 else 24)
            for (x, a, b), label in zip(inputs.tolist(), y):
                self.assertEqual(a+b == 7, seed != 501)
                self.assertEqual(label, int(table[b, table[a, obs.tolist().index(x)]]))
            for rows, group, bit in trials(seed, "ID")[1]:
                self.assertTrue((rows[:, 1] <= 4).all())
                self.assertTrue((rows[:, 1]+rows[:, 2] != 7).all())

    def test_switch(self):
        torch.set_num_threads(2)
        source = Network(32, "fixed").state_dict()
        link, batches = trials(32, "ID")
        net = Routes(32, source, link)
        x = batches[0][0]
        saved = net(x, False).detach()
        self.assertTrue(torch.equal(saved, net(x)))
        train(net, batches[:2], .001)
        self.assertTrue(torch.equal(saved, net(x, False)))
        self.assertFalse(torch.equal(saved, net(x)))
        self.assertEqual(sum(p.numel() for p in net.parameters() if p.requires_grad), 15884)

    def test_conflicting_pairs(self):
        vals = counts([1, 2, 0], [0, 2, 0], [1, 2, 0], [0, 1, 0])
        self.assertEqual((vals["both"], vals["conflicts"], vals["learned"]), (1, 2, 2))

    def test_dev_tie_and_contamination(self):
        rows = [dict(meta=dict(seed=s, rate=r, kind="ID"),
                     results=dict(genuine=dict(n=120, changed=33))) for s in DEV for r in RATES]
        self.assertEqual(choose(rows)["rate"], .001)
        rows[-1]["meta"]["seed"] = 601
        with self.assertRaises(ValueError):
            choose(rows)
