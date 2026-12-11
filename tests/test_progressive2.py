import unittest
from progressive2.data import dataset, TASKS, validate
from progressive2.learning import build_memory
from progressive2.score import accuracy

class BalancedStudyTests(unittest.TestCase):
    def test_split_and_balanced_memory(self):
        data = dataset(914)
        sets = [{r['number'] for r in data[s][TASKS[0]]} for s in ('experience', 'development', 'test')]
        self.assertFalse(sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2])
        self.assertTrue(all(n > 100 for s in sets for n in s))
        for examples in build_memory(data['experience']).values():
            self.assertEqual({r['target'] for r in examples}, {' yes', ' no'})
    def test_constant_answer_scores_half_despite_imbalance(self):
        cases = [{'target': ' yes', 'predicted': ' no'}] + [
            {'target': ' no', 'predicted': ' no'} for _ in range(9)]
        self.assertEqual(accuracy({'scores': {TASKS[0]: cases}}, TASKS[0]), .5)
    def test_contamination_rejected(self):
        data = dataset(914)
        data['test'][TASKS[0]][0] = data['experience'][TASKS[0]][0].copy()
        with self.assertRaises(ValueError):
            validate(data)
