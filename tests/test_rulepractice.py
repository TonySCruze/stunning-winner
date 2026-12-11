import unittest
from rulepractice.design import training, probes, ARMS
from ruletransfer.design import probes as old_probes
class PracticeDesign(unittest.TestCase):
    def test_new_probes_and_balance(self):
        for w in range(600,604):
            for arm in ARMS:
                rows=list(probes(w,arm))
                train=set(training(w,arm,3))
                old={q for k,q,a in old_probes(w) if k=="transfer"}
                for kind,n in (("familiar",64),("transfer",32)):
                    subset=[(q,a) for k,q,a in rows if k==kind]
                    self.assertEqual(len(set(subset)),n)
                    self.assertEqual(sum(a for q,a in subset),n//2)
                    self.assertFalse(set(subset)&train)
                    self.assertFalse({q for q,a in subset}&old)
