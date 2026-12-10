import unittest
import torch

from internal.fit import ARMS, CFG, SEEDS, Network, Environment, episodes, objective, sample
from internal.score import audit, geometry, probe, evaluate_reset, evaluate, summarize
from replication.score import oracle
from evomind.models import Predictor


class InternalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)

    def test_binary_feedback(self):
        for seed in SEEDS:
            _, rows = oracle(seed)
            audit(rows)
            data = episodes()
            self.assertTrue((data[:, 1:] != 0).all())
            self.assertFalse((data[:, 1:].sum(1) == 7).any())
            group = torch.rand(len(data), 12).argsort(1) < 6
            bit = Environment(seed).answer(data, group)
            self.assertEqual(bit.dtype, torch.bool)
            self.assertEqual(bit.shape, (360, 1))
            labels = {tuple(row[:3]): row[-1] for row in rows["seen"].tolist()}
            self.assertTrue(all(bit[i, 0] == group[i, labels[tuple(x)]]
                                for i, x in enumerate(data.tolist())))

    def test_likelihood_has_no_within_group_target(self):
        x, group = sample(episodes(), torch.Generator().manual_seed(7))
        bit = Environment(7).answer(x, group)
        z = torch.zeros(len(x), 12, requires_grad=True)
        loss = objective(z, group, bit)
        self.assertAlmostEqual(float(loss.detach()), float(torch.log(torch.tensor(2.))), places=5)
        loss.backward()
        self.assertTrue((z.grad[group == bit] < 0).all())
        self.assertTrue((z.grad[group != bit] > 0).all())
        torch.testing.assert_close(objective(z, ~group, ~bit), loss)

    def test_capacity_initialization_and_control(self):
        nets = {a: Network(80, a) for a in ARMS}
        x = episodes()[:32]
        torch.manual_seed(80)
        pilot = Predictor("staged", CFG["capacity"])
        torch.testing.assert_close(nets["staged"](x), pilot(x))
        for n in nets.values():
            self.assertLessEqual(sum(p.numel() for p in n.parameters()), 1_100_000)
            for k, v in pilot.state_dict().items():
                self.assertTrue(torch.equal(n.state_dict()[k], v))
        self.assertEqual(nets["learned"].count, 1_083_148)
        torch.testing.assert_close(nets["fixed"](x), nets["learned"](x))
        self.assertFalse(nets["fixed"].up.requires_grad)
        self.assertFalse(nets["fixed"].down.requires_grad)
        nets["learned"](x).square().mean().backward()
        for p in (nets["learned"].down, nets["learned"].up):
            self.assertGreater(float(p.grad.norm()), 0)

    def test_no_bypass_and_matched_length(self):
        h = torch.randn(72, 512)
        for arm in ("learned", "norm", "fixed"):
            n = Network(80, arm)
            transmitted = n.transmit(h)
            torch.testing.assert_close(transmitted.norm(dim=-1), torch.full((72,), 512**.5))
            if arm != "norm":
                self.assertLessEqual(int(torch.linalg.matrix_rank(transmitted)), 16)
                with torch.no_grad():
                    n.down.zero_()
                self.assertEqual(int(n.transmit(h).count_nonzero()), 0)

    def test_geometry_and_read_only_probe(self):
        s = torch.eye(12).expand(6, -1, -1)
        g = geometry(s)
        self.assertAlmostEqual(g["destination"], 1.)
        self.assertAlmostEqual(g["share"], 1.)
        self.assertAlmostEqual(g["action"], 1/6)
        net = Network(80, "learned").eval()
        moves, rows = oracle(80)
        before = {k: v.clone() for k, v in net.state_dict().items()}
        result = probe(net, moves)
        hits = evaluate(net, rows)["novel"]
        self.assertEqual(result["intact"], hits/72)
        self.assertEqual(evaluate_reset(net, Network(80, "learned"), rows), hits)
        for k, v in net.state_dict().items():
            self.assertTrue(torch.equal(before[k], v))

    def test_decisions_distinguish_utility_and_superiority(self):
        runs = []
        for seed in SEEDS:
            g = dict(destination=.2, share=.1)
            d = dict(before=g, after=dict(destination=.8, share=.7), redirect=.8, shifted=.2)
            row = dict(seed=seed, initial=dict(after=g), reset=5)
            for arm in ARMS:
                row[arm] = dict(correct=dict(single=6, seen=355, novel=45), diagnostics=d)
            runs.append(row)
        s = summarize(runs)
        self.assertTrue(s["refined"])
        self.assertFalse(s["superior"])
        with self.assertRaises(ValueError):
            summarize(runs[:-1])
