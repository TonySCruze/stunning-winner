import unittest
from promptaudit.design import operation_prompts,classify


class PromptChecks(unittest.TestCase):
    def test_match(self):
        self.assertEqual(classify("Use multiplication."),2)
        self.assertEqual(classify("Add the items."),0)
        self.assertIsNone(classify("Choose add or subtract."))
        self.assertIsNone(classify("I need more information."))

    def test_prefix(self):
        p=operation_prompts("q",1)
        self.assertEqual(p["prefix"][0],p["plain"][0])
        self.assertEqual(p["prefix"][1],"The correct operation is")
        self.assertTrue(all(x.startswith("q\n") for x,y in p.values()))
