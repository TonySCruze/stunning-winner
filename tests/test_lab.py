import json
import tempfile
import unittest
from pathlib import Path
import torch
from evomind.models import Predictor
from evomind.world import world, examples
from evomind.evaluation import evaluate
from evomind.lab import train


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.cfg = json.loads(Path("configs/pilot.json").read_text())
        cls.table = world(11)

    def test_holdout(self):
        seen, novel = [examples(self.table, s)[0] for s in ("seen", "novel")]
        pairs = lambda x: set(map(tuple, x[:, 1:].tolist()))
        self.assertFalse(pairs(seen) & pairs(novel))
        self.assertEqual((len(seen), len(novel)), (360, 72))
        self.assertEqual(pairs(novel), {(a, a % 6 + 1) for a in range(1, 7)})
        for pos in (1, 2):
            self.assertEqual(set(seen[:, pos].tolist()), set(range(1, 7)))

    def test_targets(self):
        for s in ("single", "seen", "novel"):
            inputs, labels = examples(self.table, s)
            for (x, a, b), label in zip(inputs.tolist(), labels.tolist()):
                state = x
                for action in (a, b):
                    if action:
                        state = self.table[action][state]
                self.assertEqual(label, state)

    def test_budget_and_pairing(self):
        with self.assertRaises(ValueError):
            Predictor("joint", 1_000_000)
        torch.manual_seed(11)
        first = Predictor("joint", self.cfg["capacity"])
        torch.manual_seed(11)
        second = Predictor("staged", self.cfg["capacity"])
        self.assertEqual(first.count, second.count)
        for a, b in zip(first.parameters(), second.parameters()):
            self.assertTrue(torch.equal(a, b))
        x, _ = examples(self.table, "single")
        self.assertTrue(torch.equal(first(x), second(x)))

    def test_read_only(self):
        net = Predictor("staged", self.cfg["capacity"])
        before = {k: v.clone() for k, v in net.state_dict().items()}
        evaluate(net, self.table)
        for k, v in net.state_dict().items():
            self.assertTrue(torch.equal(v, before[k]))

    def test_resume_across_curriculum_boundary(self):
        cfg = dict(self.cfg, primitive_steps=2, mixed_steps=2)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "resume.pt"
            train(cfg, 11, "joint", path, stop=2)
            resumed, _ = train(cfg, 11, "joint", path)
            full, _ = train(cfg, 11, "joint", Path(d) / "full.pt")
            for a, b in zip(resumed.parameters(), full.parameters()):
                self.assertTrue(torch.equal(a, b))
            with self.assertRaises(ValueError):
                train(cfg, 11, "staged", path)
