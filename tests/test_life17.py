import unittest
from unittest.mock import patch
from life17.credit import feedback
from life17.prepare import inputs


class ComponentTest(unittest.TestCase):
    def test_evidence(self):
        _,_,_,b,fixed=inputs()
        self.assertTrue(fixed[3])
        for color,expected in [('green',True),('blue',False)]:
            with patch('life17.credit.components',return_value=[color,'tag']):
                self.assertEqual(feedback(b[1],None,None),(True,expected,True))
                with self.assertRaises(ValueError):
                    feedback(b[0],None,None)
