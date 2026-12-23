"""Deterministic simulator checks for the read-only transfer study."""
import unittest
from genesis16r1.world import jobs,begin,advance,teacher,snapshots,call,classify
from genesis16r1.interaction import STAGES
from genesis16r1.score import totals


class Genesis16R1Tests(unittest.TestCase):
    def test_reference_actions_complete_each_development_job(self):
        for job in jobs("dev"):
            s,chat=begin(job)
            for _ in range(8):
                action=teacher(s)
                self.assertEqual(classify(s,action,True),"correct")
                advance(s,chat,action,True)
                if s.ended:
                    break
            self.assertTrue(s.confirmed and s.ended)

    def test_changed_availability_requires_refresh(self):
        job=next(j for j in jobs("dev") if j.world=="schedule" and j.data["stale"])
        s,chat=begin(job)
        for _ in range(3):
            advance(s,chat,teacher(s),True)
        self.assertTrue(s.changed)
        self.assertNotIn("rooms",s.known)
        self.assertIn("check_rooms",teacher(s))

    def test_premature_done_and_snapshot_stages(self):
        for job in jobs("dev"):
            s,_=begin(job)
            self.assertEqual(classify(s,"Done",True),"premature")
            states=snapshots(job)
            self.assertEqual(len(states),len(STAGES))
            self.assertTrue(states[-1][0].confirmed)
            self.assertEqual(teacher(states[-1][0]),"Done")

    def test_resolution_requires_evidence(self):
        job=next(j for j in jobs("dev") if j.world=="records")
        s,chat=begin(job)
        self.assertEqual(advance(s,chat,call("records","resolve_record","birch"),True),"wrong")
        self.assertFalse(s.confirmed)

    def test_equivalent_slot_spellings(self):
        job=next(j for j in jobs("dev") if j.world=="schedule")
        s,chat=begin(job)
        slot=job.data["slot"].replace("-"," ").title()
        self.assertEqual(advance(s,chat,call("schedule","check_rooms",slot),True),"correct")
        self.assertIn("rooms",s.known)
