import unittest
import torch

from replication.fit import build, training, CFG
from replication.score import audit, oracle, mechanism, remove, lookup, paired, summarize


class ReplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)

    def test_independent_splits_and_lookup(self):
        for seed in CFG["seeds"]:
            moves, rows = oracle(seed)
            data = training(seed)
            audit(data, rows)
            self.assertTrue(torch.equal(data[:72], rows["single"]))
            self.assertEqual(lookup(data, rows)["correct"], dict(single=72, seen=360, novel=6))
            for x, a, b, y in rows["novel"].tolist():
                self.assertEqual(a+b, 7)
                self.assertEqual(y, int(moves[b, moves[a, x]]))
            self.assertEqual(len(rows["novel"].unique(dim=0)), 72)
            data[100] = rows["novel"][0]
            with self.assertRaises(ValueError):
                audit(data, rows)

    def test_initial_pair_and_budget(self):
        a, b, c = [build(101, arm) for arm in ("staged", "joint", "untied")]
        for x, y in zip(a.parameters(), b.parameters()):
            self.assertTrue(torch.equal(x, y))
        for net in (a, b, c):
            self.assertEqual(net.count, sum(p.numel() for p in net.parameters()))
            self.assertLessEqual(net.count, CFG["capacity"])
        self.assertLess(abs(a.count - c.count), a.count * .01)

    def test_projection(self):
        q = torch.eye(512)[:, :11]
        h, center = torch.randn(12, 512), torch.randn(512)
        edited = remove(h, center, q)
        torch.testing.assert_close((edited-center) @ q, torch.zeros(12, 11))
        torch.testing.assert_close(edited[:, 11:], h[:, 11:])
        torch.testing.assert_close(q.roll(137, 0).T @ q.roll(137, 0), torch.eye(11))

    def test_intervention_fidelity(self):
        # Use a non-study world, with no training.
        net = build(71, "staged").eval()
        moves, rows = oracle(71)
        before = {k: v.clone() for k, v in net.state_dict().items()}
        m = mechanism(net, moves)
        for split, metric in (("novel", "intact"), ("seen", "same_swap")):
            x = rows[split]
            accuracy = (net(x[:, :3]).argmax(1) == x[:, 3]).double().mean()
            self.assertAlmostEqual(m[metric], accuracy.item())
        self.assertAlmostEqual(m["different_swap_donor"], m["same_swap"])
        self.assertAlmostEqual(m["unedited_counter"], (1-m["intact"])/11)
        for k, v in net.state_dict().items():
            self.assertTrue(torch.equal(before[k], v))

    def test_world_statistics(self):
        self.assertEqual(paired([.25]*10)["low"], .25)
        with self.assertRaises(ValueError):
            paired([1]*720)
        with self.assertRaises(ValueError):
            summarize([])
        runs = []
        for seed in CFG["seeds"]:
            null = dict(decode=0., redirect=0., redirect_control=0., removed_control=0., removed=0.)
            runs.append(dict(seed=seed, joint=dict(correct=dict(single=72, seen=360, novel=1)),
                             staged=dict(correct=dict(single=72, seen=360, novel=2)),
                             trained=null, random=null))
        result = summarize(runs)
        self.assertEqual(result["sign_flip_p"], 2/1024)
        self.assertTrue(result["replicated"])
        self.assertFalse(result["reuse_gates"])
