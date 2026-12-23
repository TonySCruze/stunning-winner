import unittest
from genesis19.world import jobs
from genesis19r2.engine import probe_states
class NativeDiagnosticTests(unittest.TestCase):
    def test_reuses_locked_roster(self):
        self.assertEqual(len(jobs("test")),7)
        self.assertEqual(len(probe_states()),13)
