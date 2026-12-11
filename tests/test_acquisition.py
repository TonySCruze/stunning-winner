import unittest
import torch
from acquisition.evaluate import cases
from acquisition.choose import choose
from acquisition.prepare import DEV, RATES
from acquisition.study import run
from combined.task import setup, trials
from internal.fit import Network

class AcquisitionTests(unittest.TestCase):
    def test_splits_and_direct_labels(self):
        for seed in (31, 32):
            obs, moves, _ = setup(seed, 'ID')
            strata = {}
            for name, n in (('acquisition', 240), ('familiar', 24), ('novel', 24)):
                inputs, labels, old = cases(seed, name)
                self.assertEqual(len(inputs), n)
                strata[name] = set(map(tuple, inputs.tolist()))
                for (x, a, b), label in zip(inputs.tolist(), labels, strict=True):
                    self.assertEqual(label, int(moves[b, moves[a, obs.tolist().index(x)]]))
            exposed = {tuple(t) for x, _, _ in trials(seed, 'ID')[1] for t in x.tolist()}
            self.assertTrue(exposed <= strata['acquisition'])
            self.assertFalse(exposed & (strata['familiar'] | strata['novel']))
            self.assertFalse(strata['familiar'] & strata['novel'])

    def test_development_selection_and_leak_rejection(self):
        rows = [dict(meta=dict(seed=s, kind='ID', rate=r), result=dict(strata={
                'acquisition': dict(adapted_counts=dict(n=240, changed=100))})) for s in DEV for r in RATES]
        self.assertEqual(choose(rows)['rate'], .001)
        rows[-1]['result']['strata']['novel'] = {}
        with self.assertRaises(ValueError):
            choose(rows)

    def test_independent_frozen_return(self):
        torch.set_num_threads(2)
        source = Network(601, 'fixed').state_dict()
        result = run(601, source, .001)
        self.assertEqual(result['freeze_total'], 1083148)
        self.assertEqual(result['strata']['acquisition']['frozen'], result['strata']['acquisition']['returned'])
        self.assertGreater(result['distinct_exposed'], 0)
