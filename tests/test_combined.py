import unittest
import torch

from combined.choose import threshold
from combined.evaluate import cases, evaluate
from combined.prepare import ARMS, SINGLE, COMBO
from combined.task import setup, trials, update
from internal.fit import Network
from plasticity.task import Episode


class CombinedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)

    def test_oracle_matches_simulator(self):
        for seed, n in ((401, 120), (81, 24)):
            for kind in SINGLE + COMBO:
                obs, table, link = setup(seed, kind)
                changed, target, clean, original = cases(seed, kind)
                x, a, b = clean.unbind(1)
                self.assertEqual(len(x), n)
                self.assertTrue((a >= 5).all())
                self.assertTrue(((a+b == 7) == (n == 24)).all())
                self.assertTrue(torch.equal(obs[x], changed[:, 0]))
                self.assertTrue(torch.equal(target, table[b, table[a, x]]))
                self.assertEqual(int((target != original).sum()) if n == 24 else 0,
                                 12 if n == 24 and "D" in kind else 0)
                self.assertEqual(len(link[0]), 6 if "C" in kind else 16)

    def test_feedback_and_split(self):
        _, base = trials(81, "clean")
        for k in SINGLE + COMBO:
            obs, table, _ = setup(81, k)
            for (raw, group, _), (x, g, bit) in zip(base, trials(81, k)[1], strict=True):
                loc, a, b = raw.unbind(1)
                self.assertTrue((a <= 4).all() and (a+b != 7).all())
                self.assertTrue(torch.equal(group, g))
                self.assertTrue(torch.equal(obs[loc], x[:, 0]))
                self.assertTrue(torch.equal(bit, g.gather(1, table[b, table[a, loc]][:, None])))

    def test_return_and_cost(self):
        source = Network(81, "fixed").state_dict()
        link, batches = trials(81, "IDC")
        for arm in ARMS:
            net, info = update(81, source, link, batches[:2], arm)
            self.assertLessEqual(info["total"]+352, 1100000)
            result = evaluate(net, 81, "IDC", arm)
            self.assertIs(net.link, link)
            self.assertAlmostEqual(result["utility"], (3*result["current"]+result["retained"])/96
                                   - .02*(arm != "freeze"))
            intact = Episode(81, net.state_dict(), setup(81, "clean")[2], "freeze")
            self.assertEqual(result["retained"], evaluate(intact, 81, "clean", "freeze")["current"])

    def test_threshold(self):
        self.assertEqual(threshold([0, .95]), "freeze")
        self.assertEqual(threshold([0, .949]), "channel")
