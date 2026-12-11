import unittest
from progressive.data import TASKS, answer, dataset, fingerprint, validate
from progressive.evaluate import summarize
from progressive.learning import build_memory, prompt_with_memory


class ProgressiveDataTests(unittest.TestCase):
    def test_deterministic_disjoint_splits(self):
        rows = dataset(812)
        self.assertEqual(fingerprint(rows), fingerprint(dataset(812)))
        self.assertNotEqual(fingerprint(rows), fingerprint(dataset(813)))
        train = {r['number'] for r in rows['experience'][TASKS[0]]}
        for name in ('development', 'test'):
            self.assertFalse(train & {r['number'] for r in rows[name][TASKS[0]]})

    def test_labels_and_contamination(self):
        self.assertEqual(answer('even', 48), ' yes')
        self.assertEqual(answer('multiple_of_three', 49), ' no')
        self.assertEqual(answer('greater_than_fifty', 50), ' no')
        rows = dataset(812)
        rows['test'][TASKS[0]][0] = dict(rows['experience'][TASKS[0]][0])
        with self.assertRaises(ValueError):
            validate(rows)

    def test_memory_uses_only_experience_and_summary_preserves_tasks(self):
        rows = dataset(812)
        memory = build_memory(rows['experience'])
        test_numbers = {r['number'] for r in rows['test'][TASKS[0]]}
        for task in TASKS:
            self.assertEqual(len(memory[task]), 2)
            self.assertFalse(test_numbers & {r['number'] for r in memory[task]})
            self.assertTrue(prompt_with_memory('held-out question', memory[task]).endswith('held-out question'))
        scores = {task: [{'predicted': ' yes', 'target': ' yes'},
                         {'predicted': ' no', 'target': ' yes'}] for task in TASKS}
        result = summarize(scores, TASKS[:2])
        self.assertEqual(result['overall'], .5)
        self.assertEqual(set(result['per_task']), set(TASKS[:2]))
