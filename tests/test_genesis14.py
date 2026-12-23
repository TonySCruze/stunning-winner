"""Prospective deterministic checks for the GENESIS-14 study."""
import unittest
from genesis14.world import jobs,begin,teacher,apply,call,classify
from genesis14.engine import keep


class Genesis14StudyTests(unittest.TestCase):
    def test_missing_sources_are_acquired_before_placement(self):
        for job in jobs("dev"):
            if job.scenario not in ("neither","inspected","guided"):
                continue
            s,chat=begin(job)
            if not (s.type_known and s.rule_known):
                dest=job.rule[("fragile","chilled","standard").index(job.typ)]
                self.assertEqual(classify(s,call("place",dest),True),"wrong")
                after,event=apply(s,chat,call("place",dest),True)
                self.assertEqual(event,"missing")
                self.assertFalse(after.placed)
                self.assertEqual(after,s)

    def test_teacher_completes_development_states(self):
        for job in jobs("dev"):
            s,chat=begin(job)
            for _ in range(4):
                answer=teacher(s)
                self.assertEqual(classify(s,answer,True),"correct")
                s,_=apply(s,chat,answer,True)
                if s.ended:
                    break
            self.assertTrue(s.placed and s.ended)

    def test_continuation_limits(self):
        base=dict(goal=dict(correct=5,premature=0),retention=dict(correct=6),
                  retention13=dict(correct=6))
        cand=dict(goal=dict(correct=4,premature=1),retention=dict(correct=5),
                  retention13=dict(correct=5))
        self.assertTrue(keep(base,base,cand))
        cand["goal"]["premature"]=2
        self.assertFalse(keep(base,base,cand))
        cand["goal"]["premature"]=1
        cand["retention13"]["correct"]=4
        self.assertFalse(keep(base,base,cand))
