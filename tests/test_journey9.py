import unittest
from journey9.choose import *
from lineage.scoring import score


class Journey(unittest.TestCase):
    def test_rubric(self):
        p = lesson("Nimbus")["probe"]
        for text in ("Garden.", "garden"):
            self.assertTrue(score(text,p)["correct"])
        for text in ("cellar","garden or attic","garden, actually cellar","maybe garden","in the garden"):
            self.assertFalse(score(text,p)["correct"])
        free = dict(question="Where?",expected=["The Nimbus collection is in the garden."])
        self.assertTrue(score("The garden houses the Nimbus collection.",free)["correct"])
        self.assertIsNone(score("Maybe it is in the garden",free)["correct"])

    def test_filter(self):
        rows = {k:lesson(k) for k in FACTS}
        rows["Nimbus"]["verified"] = False
        rows["Kestrel"]["attempt"] = "poison"
        self.assertEqual(retrieve(rows,"Nimbus Kestrel collection"),"Kestrel collection: attic.\n")

    def test_retry(self):
        for safe in (False,True):
            gates = dict(control_retention=safe,old_retention=True,new_learning=False)
            self.assertEqual(review(dict(decision=dict(gates=gates)))[1],40 if safe else 24)
