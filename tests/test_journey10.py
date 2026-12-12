import unittest
from journey10.choose import lesson, pair, retrieve
from journey10.meaning import judge
from lineage.scoring import validate_response_mode

class Natural(unittest.TestCase):
    def test_calendar(self):
        # Operator labels for an independent fictional example.
        p = dict(question="Where is the Pearl festival?",expected=["Madrid"])
        for label, examples in [
            (True, ["Madrid hosts the Pearl festival.", "It is held in Madrid.", "In Madrid."]),
            (False, ["The Pearl festival is in Lisbon."]),
            (None, ["The Pearl festival is in Madrid but it isn't in Madrid.",
                    "Madrid or Lisbon.", "Maybe Madrid.", "Madrid has museums.",
                    "The other festival is in Madrid.", "It isn't held in Madrid.",
                    "Visit Madrid for the Pearl festivities!"])]:
            for text in examples:
                self.assertIs(judge(text,p),label,text)

    def test_history(self):
        rows = pair("Copper")
        history = {"Copper":rows[0]}
        for row in rows:
            for p in (row,row["probe"]):
                self.assertNotIn("response_mode",p)
                validate_response_mode(p)
                validate_response_mode(dict(question=retrieve(history,p["question"])+p["question"]))
        self.assertEqual(retrieve(history,"Other"),"")
