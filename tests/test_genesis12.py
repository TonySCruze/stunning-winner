import unittest
from genesis12.world import cases,initial,desired,decision,apply
from genesis12.views import views
from genesis12.engine import schedule,keep
from genesis05.train import call


class Genesis12Tests(unittest.TestCase):
    def test_splits_and_pairs(self):
        groups=[{c.item for c in cases(s)} for s in ("train","dev","test")]
        self.assertFalse(groups[0]&groups[1] or groups[0]&groups[2] or groups[1]&groups[2])
        for split,n in (("train",36),("dev",12),("test",36)):
            self.assertEqual(len(list(cases(split))),n)
            for c in cases(split):
                chat,event=initial(c)
                answer=desired(c,event)
                self.assertEqual(decision(c,event,answer,True),"correct")
                self.assertEqual(decision(c,event,"Done",True),
                                 "correct" if event=="placed" else "premature")
                a,b=views(c,event)
                self.assertNotIn(c.item,a+b)

    def test_rejected_then_retrieved_then_placed(self):
        c=next(c for c in cases("train") if c.kind=="rejected")
        chat,event=initial(c)
        self.assertEqual(event,"wrong")
        event,_=apply(chat,c,desired(c,event),True)
        self.assertEqual(event,"lookup")
        event,_=apply(chat,c,desired(c,event),True)
        self.assertEqual(event,"placed")
        self.assertEqual(desired(c,event),"Done")
        self.assertEqual(decision(c,event,call("place",c.target),True),"extra")

    def test_schedule(self):
        s=schedule()
        self.assertEqual([len(b) for b in s],[6,6,6])
        self.assertIsNone(s[0][0][1])
        self.assertEqual(s,schedule())
        self.assertTrue(keep(dict(correct=4,premature=1,extra=1),dict(correct=3,premature=2,extra=2)))
