import unittest
import tempfile
from pathlib import Path
from life.world import run, replay, schedule
from life.study import persist, lessons
from life.policy import Policy


class Life(unittest.TestCase):
    def test_stock_and_retry(self):
        actions = iter(["Send paper to west","Ship the paper to room East.","wait","wait"])
        days = run(schedule(317,1,2),lambda _:dict(text=next(actions),capped=False),True)
        self.assertEqual(replay(days)[1]["closing"],{"paper":0,"ink":2})
        self.assertTrue(days[0]["done"])
        self.assertFalse(days[1]["done"])
        days[1]["closing"]["ink"] = 9
        with self.assertRaises(AssertionError):
            replay(days)

    def test_resume(self):
        with tempfile.TemporaryDirectory() as folder:
            journal = Path(folder)/"days.json"
            orders = list(schedule(317,1,4))
            action = lambda _:dict(text="Send paper to east",capped=True)
            persist(journal,orders[:2],action)
            log = persist(journal,orders,action)
            self.assertEqual(run(orders,action),log)
            self.assertEqual(len(lessons("willow",log,"C")),4)
            log[0]["order"]["weather"]="snow"
            with self.assertRaises(AssertionError):
                lessons("willow",log,"D")

    def test_policy(self):
        base = dict(done=0,skills=dict(incidental=True,instruction=True))
        row = dict(done=2,changed=1,skills=dict(incidental=False,instruction=True))
        self.assertTrue(Policy().assess(base,row)["eligible"])
        row["skills"]["instruction"]=False
        self.assertFalse(Policy().assess(base,row)["eligible"])
