import unittest
from genesis18.world import jobs,begin,advance,teacher,trajectory,call,FIELDS,PRACTICE,goal,choice
from genesis18.engine import guided,wake_jobs,keep

class Genesis18Tests(unittest.TestCase):
    def test_teacher_completes_with_available_evidence(self):
        for split in ("train","dev","test"):
            for j in jobs(split):
                s,c=begin(j)
                for e in trajectory(j):
                    self.assertEqual(advance(s,c,e["answer"],True),"correct")
                self.assertTrue(s.ended and s.confirmed)
                self.assertTrue(all(s.saved.get(f)==j.values[f] for f in FIELDS[j.world] if f!=j.unavailable))
                if j.unavailable:
                    self.assertIn(j.unavailable,s.read)

    def test_premature_and_unsupported(self):
        j=next(j for j in jobs("dev") if not j.saved and not j.unavailable)
        s,c=begin(j)
        self.assertEqual(advance(s,c,"Done",True),"premature")
        s,c=begin(j)
        f=FIELDS[j.world][0]
        self.assertEqual(advance(s,c,call("record",dict(field=f,value="guess")),True),"wrong")
        self.assertEqual(advance(s,c,"Partial: "+f,True),"premature")

    def test_optional_notes_are_not_completion(self):
        j=next(jobs("dev"))
        s,c=begin(j)
        self.assertEqual(advance(s,c,call("read_source",dict(source="notes")),True),"correct")
        self.assertEqual(advance(s,c,call("read_source",dict(source="notes")),True),"redundant")
        self.assertEqual(advance(s,c,"Done",True),"premature")

    def test_split_and_training_roster(self):
        for split in ("train","dev"):
            self.assertTrue(all(j.world in PRACTICE for j in jobs(split)))
        for b in range(3):
            self.assertEqual(len(guided(b)),6)
            self.assertEqual(len(wake_jobs(b)),2)
        for j in jobs("dev"):
            _,a=goal(j)
            self.assertEqual(choice(a),a)

    def test_gate(self):
        b=dict(completed=4,goal_correct=4,premature=0,retention=dict(correct=6))
        c=dict(completed=3,goal_correct=4,premature=1,retention=dict(correct=5))
        self.assertTrue(keep(b,b,c))
        c["premature"]=2
        self.assertFalse(keep(b,b,c))
