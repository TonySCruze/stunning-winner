import unittest
from resourcechoice.runtime import run, observe
from resourcechoice.score import grade


class Actions(unittest.TestCase):
    def test_limits(self):
        for call in ("mul 10000 1", "exec 2 3", "add 3 4 5", "div 1 0", "sub -1 1.0"):
            self.assertIn("error", observe(call, True))
        self.assertEqual(observe("mul 3 4", False)["error"], "disabled")
        self.assertEqual(observe("sub -3 4", True)["result"], -7)

    def test_trace(self):
        outputs = iter(["CALCULATE mul 3 4", "ANSWER 12"])
        trace = run(lambda p: dict(text=next(outputs), capped=False), "example")
        self.assertTrue(grade(("CALCULATE","calculator","12","mul 4 3"),trace)["complete"])
        self.assertEqual(run(lambda p: dict(text="CALCULATE sub 1 2", capped=False),"x")["stop"],"limit")
        self.assertIsNone(run(lambda p: dict(text="12", capped=False),"3 * 4")["observation"])
