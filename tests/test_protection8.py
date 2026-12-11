import unittest
from protection8.design import credit,cases,ARMS
class ProtectionScoring(unittest.TestCase):
    def test_semantic_alias_and_instruction(self):
        self.assertTrue(credit("7","seven",["seven"]))
        self.assertTrue(credit("Hello!","hello",["hello"],True))
        self.assertFalse(credit("The hello.","hello",["hello"],True))
        self.assertFalse(credit("Not yellow.","yellow",["yellow","purple"]))
    def test_new_experience_is_separate(self):
        for phase in ("dev","test"):
            old,new,controls=cases(phase,0)
            self.assertFalse({r["teach"] for r in old}&{r["teach"] for r in new})
            self.assertTrue(all(r["teach"]!=r["question"] for r in new))
