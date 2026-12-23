import unittest
from genesis19.world import jobs,begin,advance,teacher,trajectory,training,PRACTICE
from genesis19.engine import probe_states,probe_outcome

class Genesis19Tests(unittest.TestCase):
    def test_teacher_and_splits(self):
        for j in jobs("train")+jobs("dev")+jobs("test"):
            s,c=begin(j)
            for e in trajectory(j):
                self.assertEqual(advance(s,c,e["answer"]),"correct")
            self.assertTrue(s.ended and s.confirmed)
        self.assertTrue(all(j.world in PRACTICE for j in jobs("train")+jobs("dev")))
        self.assertEqual(len(jobs("test")),7)
        self.assertEqual(len(training()),21)

    def test_stop_and_missing(self):
        j=jobs("train")[2]
        s,c=begin(j)
        self.assertEqual(advance(s,c,"Done"),"premature")
        j=jobs("train")[3]
        s,c=begin(j)
        self.assertEqual(advance(s,c,"Partial route"),"premature")
        s,c=begin(j)
        self.assertEqual(advance(s,c,"read route"),"wrong")
        self.assertEqual(advance(s,c,"read label"),"correct")
        self.assertEqual(advance(s,c,"read route"),"correct")
        self.assertEqual(advance(s,c,"Partial route"),"correct")

    def test_use_observed_values(self):
        j=jobs("train")[0]
        s,c=begin(j)
        self.assertEqual(advance(s,c,"set wrong"),"wrong")
        self.assertEqual(advance(s,c,teacher(s)),"correct")
        self.assertEqual(advance(s,c,"Done"),"correct")

    def test_probes_match_teacher(self):
        for row in probe_states():
            s,c=begin(row["job"])
            for m in row["chat"][2:]:
                if m["role"]=="assistant":
                    advance(s,c,m["content"])
            self.assertEqual(probe_outcome(row,dict(text=teacher(s),ended=True)),"correct")
