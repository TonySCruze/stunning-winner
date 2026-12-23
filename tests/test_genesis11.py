import unittest
from dataclasses import replace
from genesis11.world import jobs,examples,schedule,teacher,step,views,TRAIN,DEV,TEST
from genesis11.interaction import score
from genesis11.engine import accepted


class Genesis11Tests(unittest.TestCase):
    def test_splits(self):
        train={s.item for s in jobs("train")}
        dev={s.item for s in jobs("dev")}
        test={s.item for s in jobs("test")}
        self.assertFalse(train & dev or train & test or dev & test)
        self.assertEqual([len(list(jobs("test",i))) for i in range(3)],[6]*3)

    def test_teacher_and_feedback(self):
        for s in jobs("train"):
            for i in range(3):
                nxt,event=step(s,teacher(s))
                self.assertIn(event,("lookup","placed","done"))
                if event=="done":
                    self.assertTrue(s.confirmed)
                    break
                s=nxt
            else:
                self.fail("teacher did not finish")
        s=next(jobs("train"))
        self.assertEqual(step(s,"Done")[1],"premature")
        self.assertEqual(step(s,"help")[1],"help")
        self.assertEqual(step(s,"place nonsense")[1],"invalid")

    def test_replay(self):
        rows=schedule()
        self.assertEqual([len(x) for x in rows],[8]*3)
        self.assertEqual([len(r) for _,r in rows[0]][:4],[0,1,2,3])
        self.assertEqual(rows,schedule())
        for b,group in enumerate(rows):
            self.assertEqual([s for s,_ in group],examples(b))

    def test_views_and_gate(self):
        s=next(jobs("train"))
        a,b=views(s)
        self.assertNotIn(s.item,a+b)
        self.assertNotEqual(views(s),views(replace(s,confirmed=True)))
        self.assertTrue(accepted(dict(completed=3,premature=1),dict(completed=2,premature=2)))
        self.assertFalse(accepted(dict(completed=3,premature=1),dict(completed=1,premature=1)))

    def test_score(self):
        s=next(jobs("train"))
        rec=dict(traces=[[dict(text="Done",ended=True,event="premature",inputs=5,tokens=2)]],seconds=0)
        r=score([s],rec)
        self.assertEqual(r["premature"],1)
        self.assertIsNone(r["actions_per_completion"])
