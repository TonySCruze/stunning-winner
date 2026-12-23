import unittest
from genesis19r2.engine import probe_states
class NativeProbeTests(unittest.TestCase):
    def test_all_review_states(self):
        self.assertEqual(sum(r["job"].world=="review" for r in probe_states()),8)
