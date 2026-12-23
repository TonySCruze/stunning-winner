import unittest
from genesis19r2.model import ARMS,TRAIN
from genesis19r2.engine import RAM_LIMIT
class Genesis19R2Tests(unittest.TestCase):
    def test_resource_and_roster(self):
        self.assertEqual(len(ARMS),7)
        self.assertEqual(len(TRAIN),3)
        self.assertEqual(RAM_LIMIT,int(9.5*1024**3))
