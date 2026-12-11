import copy
import unittest
from progressive.choose import choose
from progressive.config import ARMS, DEV, TEST
from progressive.data import TASKS
from progressive.score import analyze


def record(seed, arm, phase, initial, final):
    stages = []
    for index in range(4):
        correct = initial if index == 0 else final
        cases = [{'predicted': ' yes' if i < correct else ' no', 'target': ' yes'}
                 for i in range(20)]
        stages.append({'scores': {t: copy.deepcopy(cases) for t in TASKS},
                       'language_loss': [1.] * 6})
    return {'meta': {'seed': seed, 'arm': arm, 'phase': phase}, 'stages': stages}


class ProgressiveStudyTests(unittest.TestCase):
    def test_decision_uses_all_development_records(self):
        rows = [record(s, a, 'dev', 8, 10) for s in DEV for a in ARMS]
        decision = choose(rows)
        rows[0]['stages'][1]['language_loss'][0] = 2.
        self.assertNotEqual(decision['development_sha256'], choose(rows)['development_sha256'])
        rows.pop()
        with self.assertRaises(ValueError):
            choose(rows)

    def test_primary_gate_and_loss_flags(self):
        rows = [record(s, a, 'test', 8, 10 if a == 'combined' else 9)
                for s in TEST for a in ARMS]
        result = analyze(rows)
        self.assertTrue(result['passed'])
        self.assertAlmostEqual(result['gain'], .1)
        for row in rows:
            if row['meta']['arm'] == 'combined':
                row['stages'][1]['scores'][TASKS[0]] = [
                    {'predicted': ' yes', 'target': ' yes'} for _ in range(20)]
        self.assertTrue(analyze(rows)['loss_flags'])
        for row in rows:
            if row['meta']['arm'] == 'combined':
                row['stages'][3]['scores'] = row['stages'][0]['scores']
        self.assertFalse(analyze(rows)['passed'])
