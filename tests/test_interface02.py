import unittest
from interface02.actions import interact,parse,Calculate
from interface02.score import grade


class Interface(unittest.TestCase):
    def scripted(self,arm,answers,enabled=True):
        seq=iter(answers)
        return interact(arm,"sample",lambda p,m:dict(text=next(seq),capped=False,
            seconds=0,input_tokens=1,generated_tokens=1),enabled)

    def test_schema(self):
        for raw in ["CALCULATE mod 2 3","CALCULATE add 4","CALCULATE mul 5 10000",
                    "ASK ","ANSWER one\ntwo","CALCULATE div 2 3 4","CALCULATE sub 1.0 2"]:
            with self.assertRaises(ValueError):
                parse(raw)
        self.assertEqual(parse("CALCULATE add -5 6").operands,(-5,6))
        with self.assertRaises(ValueError):
            Calculate(action="CALCULATE",operation="add",operands=(True,1))

    def test_feedback_and_permission(self):
        r=self.scripted("B",["bad","CALCULATE sub 8 2","ANSWER 6"])
        self.assertTrue(grade(("CALCULATE","calculator","6","sub 8 2"),r)["complete"])
        self.assertEqual(self.scripted("D",["CALCULATE","mul 2 3"],False)["stop"],"disabled")
        self.assertEqual(self.scripted("C",["CALCULATE div 1 0"])["stop"],"division by zero")
        self.assertEqual(self.scripted("B",["bad","still bad"])["stop"],"invalid")
