import unittest
from style11.config import GUIDANCE
from style11.data import DEV
from style11.sealed import TEST
from style11.score import summary
from lineage.scoring import validate_response_mode
class StyleStudy(unittest.TestCase):
    def test_roster_and_natural_prompts(self):
        self.assertEqual(len(DEV),2);self.assertEqual(len(TEST),10)
        self.assertEqual(len({r["question"] for r in DEV+TEST}),12)
        for r in DEV+TEST: validate_response_mode(dict(question=r["question"]+GUIDANCE))
    def test_no_credit_for_pretty_wrong_answers(self):
        labels={k+"-"+a:dict(content=True,presentation=1) for k in ("T0","T1","T2","T3","F0","F1","F2","U0","U1","U2") for a in ("current","guided")}
        for k in ("T0","T1"): labels[k+"-guided"]["presentation"]=2
        d=dict(test_review=labels,test=dict(runs={}))
        self.assertTrue(summary(d,{})[0]["passed"])
        labels["U0-guided"]["content"]=False
        self.assertFalse(summary(d,{})[0]["passed"])
