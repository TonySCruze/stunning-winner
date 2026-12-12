import unittest
from collections import Counter
from encoding04.design import DEV,conditions
from encoding04.probe import normalize
from encoding04.score import metrics


class EncodingTest(unittest.TestCase):
    def test_balance(self):
        rows=[r for r in conditions(DEV[:1]) if r["arm"]=="codes"]
        self.assertEqual(len(rows),16)
        for op in range(4):
            self.assertEqual(len({(r["labels"][op],(op-r["order"])%4) for r in rows}),16)
        self.assertEqual([r["prompt"] for r in list(conditions(DEV))[:3]],
                         [next(conditions(DEV))["prompt"]]*3)

    def test_invariant_token(self):
        rows=[]
        for r in conditions(DEV[:1]):
            if r["arm"]=="codes":
                rows.append(dict(r,selected=r["labels"].index("B"),token="B",ids=[1,2,3,4],
                                 unmasked_top_id=0,mass=.01,probabilities=normalize([3]*4)))
        m=metrics(rows,DEV)
        self.assertEqual((m["stable_token"],m["stable_selected"],m["correct"]),(4,0,4))
        self.assertAlmostEqual(sum(normalize([-10000,-9999,-10001,-9998])),1)
