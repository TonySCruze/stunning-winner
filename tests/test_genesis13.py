import unittest
from genesis13.world import jobs,begin,teacher,apply,classify,call,TYPES
from genesis13.engine import keep
from genesis13.retention import retention


class Genesis13Tests(unittest.TestCase):
    def test_splits(self):
        sets=[{j.item for j in jobs(s)} for s in ("train","dev","test")]
        self.assertFalse(sets[0]&sets[1] or sets[0]&sets[2] or sets[1]&sets[2])
        self.assertEqual([len(list(jobs(s))) for s in ("train","dev","test")],[24,8,24])
        self.assertEqual(len(retention("test")),6)

    def test_teacher_trajectory(self):
        for j in jobs("train"):
            s,chat=begin(j)
            self.assertEqual(classify(s,"Done",True),"correct" if s.placed else "premature")
            for _ in range(5):
                action=teacher(s)
                self.assertEqual(classify(s,action,True),"correct")
                s,_=apply(s,chat,action,True)
                if s.ended:
                    break
            self.assertTrue(s.ended and s.placed)

    def test_rejection_and_redundancy(self):
        j=next(j for j in jobs("train") if j.scenario=="rejected")
        s,chat=begin(j)
        self.assertFalse(s.placed)
        self.assertEqual(classify(s,call("guide","routing"),True),"redundant")
        s,_=apply(s,chat,teacher(s),True)
        self.assertTrue(s.placed)
        self.assertEqual(classify(s,call("place",j.bins[0]),True),"extra")

    def test_gate(self):
        b=dict(goal=dict(correct=4,premature=0),retention=dict(correct=5))
        c=dict(goal=dict(correct=3,premature=1),retention=dict(correct=4))
        self.assertTrue(keep(b,b,c))
        c["retention"]["correct"]=3
        self.assertFalse(keep(b,b,c))
