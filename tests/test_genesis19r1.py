import unittest
from genesis19r1.model import ARMS,TRAIN

class Genesis19R1Tests(unittest.TestCase):
    def test_arm_roster(self):
        self.assertEqual(len(ARMS),7)
        self.assertEqual(len(TRAIN),3)
        self.assertTrue(set(TRAIN)<=set(ARMS))
