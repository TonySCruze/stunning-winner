import unittest
from genesis17.world import jobs,begin,teacher,advance,trajectory,goal,choice,call,PRACTICE
from genesis17.engine import keep,guided,wake_jobs


class Genesis17Tests(unittest.TestCase):
    def test_practice_trajectories_complete(self):
        for split in ("train","dev"):
            for job in jobs(split):
                self.assertIn(job.world,PRACTICE)
                s,c=begin(job)
                steps=trajectory(job)
                for e in steps:
                    self.assertEqual(advance(s,c,e["answer"],True),"correct")
                self.assertTrue(s.confirmed and s.ended)

    def test_goal_choices_and_direct_answers(self):
        for j in jobs("dev"):
            _,answer=goal(j)
            self.assertEqual(choice(answer+"."),answer)
        j=next(j for j in jobs("dev") if j.world=="convert" and j.data["visible"])
        s,c=begin(j)
        self.assertEqual(advance(s,c,teacher(s),True),"correct")
        self.assertTrue(s.ended)

    def test_missing_evidence_and_premature_stop(self):
        j=next(j for j in jobs("dev") if j.world=="loan" and not j.data["already"])
        s,c=begin(j)
        self.assertEqual(advance(s,c,"Done",True),"premature")
        j=next(j for j in jobs("train") if j.world=="loan" and not j.data["given_item"]
               and not j.data["already"])
        s,c=begin(j)
        self.assertEqual(advance(s,c,call("loan","lend",j.name),True),"wrong")
        self.assertFalse(s.confirmed)

    def test_training_roster_and_gate(self):
        for b in range(3):
            self.assertEqual(len(guided(b)),6)
            self.assertEqual(len(wake_jobs(b)),2)
        base=dict(completed=4,goal_correct=4,premature=0,retention=dict(correct=6))
        cand=dict(completed=3,goal_correct=3,premature=1,retention=dict(correct=5))
        self.assertTrue(keep(base,base,cand))
        cand["retention"]["correct"]=4
        self.assertFalse(keep(base,base,cand))
