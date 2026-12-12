import unittest
from style12.common import verdict
from style12.data import training,DEV
from style12.sealed import TEST
from style12.config import prompted
from lineage.scoring import validate_response_mode
class TrainedStyle(unittest.TestCase):
    def test_training_and_split(self):
        rows=training();self.assertEqual(len(rows),16)
        self.assertEqual(sum(r["source"]=="Accepted LM-N10 calendar teaching" for r in rows),6)
        self.assertFalse({r["question"] for r in rows}&{prompted(r["question"]) for r in DEV+TEST})
        for r in rows:validate_response_mode(r)
    def test_acceptance_requires_content_and_no_regressions(self):
        a={k:dict(content=True,presentation=1) for k in ("D0","D1","DF0")}
        b={k:dict(v) for k,v in a.items()}
        b["D0"]["presentation"]=b["D1"]["presentation"]=2
        self.assertTrue(verdict(a,b,list(a))["accepted"])
        b["DF0"]["content"]=False
        self.assertFalse(verdict(a,b,list(a))["accepted"])
        b["DF0"]["content"]=True;b["DF0"]["presentation"]=0
        self.assertFalse(verdict(a,b,list(a))["accepted"])
