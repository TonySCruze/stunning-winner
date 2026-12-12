import unittest
from skills03.tasks import trial
from skills03.score import grade,operands


class Skills(unittest.TestCase):
    def generate(self,mode_map):
        def reply(prompt,mode):
            return dict(text=mode_map[mode],seconds=0,capped=False,input_tokens=1,generated_tokens=1)
        return reply

    def test_isolation(self):
        for skill,mode,output in [("resource","label","ASK"),("operation","operation","add"),
                                  ("arguments","arguments","8 7")]:
            r=trial(self.generate({mode:output}),"test",skill,"mul 5 6")
            self.assertNotIn("5 6",r["turns"][0]["prompt"])
            self.assertNotIn("observation",r)
        self.assertTrue(operands("6 5","mul 5 6"))
        self.assertFalse(operands("6 5","div 5 6"))

    def test_result_and_unit(self):
        f=self.generate({"quantity":"30 coins"})
        h=trial(f,"test","hidden","mul 5 6")
        self.assertNotIn("30",h["turns"][0]["prompt"])
        v=trial(f,"test","observation","mul 5 6")
        self.assertTrue(grade(v,("test","mul 5 6","coins"))["correct"])
        self.assertFalse(grade(v,("test","mul 5 6","books"))["correct"])

    def test_error_propagation(self):
        f=self.generate(dict(label="CALCULATE",operation="div",arguments="5 0"))
        row=trial(f,"test","combined")
        self.assertEqual(row["observation"]["error"],"division by zero")
        self.assertFalse(grade(row,("test","CALCULATE","mul 5 6","books"))["correct"])
