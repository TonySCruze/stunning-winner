import unittest
from genesis03.score import *


class Diagnosis(unittest.TestCase):
    def test_balance(self):
        meta()
        a,b=list(training(False)),list(training(True))
        self.assertEqual([x['answer'] for x in a],[x['answer'] for x in b])
        self.assertEqual(sum(x['user']!=y['user'] for x,y in zip(a,b)),120)
        self.assertFalse({x['user'] for x in a+b} & {x['user'] for x in probes()})

    def test_matched(self):
        rows=[dict(case=c,output=c['answer'],limit=False) for c in probes()]
        for m in measure(rows).values():
            self.assertEqual((m['semantic'],m['pairs'],m['constant']),(40,20,0))
        self.assertEqual(*[[r['case']['answer'] for r in rows if r['case']['novel']==v] for v in [True,False]])
