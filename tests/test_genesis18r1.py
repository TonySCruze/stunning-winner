import unittest
from genesis18r1.world import jobs,anchors
from genesis18.world import trajectory,HOLDOUT
class Genesis18R1Tests(unittest.TestCase):
    def test_fresh_roster(self):
        js=list(jobs())
        self.assertEqual(len(js),7)
        self.assertEqual(sum(j.world==HOLDOUT for j in js),4)
        self.assertEqual(len(anchors()),6)
        for j in js:
            self.assertTrue(trajectory(j))
