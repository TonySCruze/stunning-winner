import unittest
from recovery01.material import LESSONS,REPLAY,CONFIG
from recovery01.score import paired,grade
from naturalio.runtime import request


class RecoveryChecks(unittest.TestCase):
    def test_design(self):
        self.assertEqual(4*(len(LESSONS)+len(REPLAY)),CONFIG["steps"])
        self.assertEqual(len({p for row in LESSONS for p in (row[2],row[4])}),2*len(LESSONS))
        for family,_,_,answer,_,expected in LESSONS:
            if family=="tool":
                request(answer)
                request(expected)

    def test_recovery_requires_loss(self):
        self.assertEqual(paired([1,0,1],[0,0,1],[1,1,0]),dict(regressed=[1],recovered=[1],gained=[1,2],lost=[3]))
        item=("read",False,"question","green")
        row=dict(stop="reply",final="Green.",turns=[dict(text="Green.")],observation=None)
        self.assertTrue(grade(item,row)["correct"])
        row.update(stop="incomplete")
        self.assertFalse(grade(item,row)["correct"])
