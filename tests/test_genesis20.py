import unittest
from genesis20.model import ARMS, TRAIN, SEED
from genesis20.engine import RAM_LIMIT


class Genesis20Tests(unittest.TestCase):
    def test_roster_and_limits(self):
        self.assertEqual(len(ARMS), 4)
        self.assertEqual(len(TRAIN), 2)
        self.assertEqual(SEED, 4020)
        self.assertEqual(RAM_LIMIT, int(10.5 * 1024 ** 3))
