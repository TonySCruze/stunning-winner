import unittest
from unittest.mock import Mock
from naturalio.runtime import interact,request,Wire,MARKER
from autoresearch.prompt_review import validate,CRITERIA


class NaturalTests(unittest.TestCase):
    def test_roles_and_execution(self):
        g=Mock(side_effect=[dict(text="Calculator: 8*9",capped=False),dict(text=" 72.",capped=False)])
        row=interact(g,"What is eight times nine?","Leaf")
        self.assertEqual([m["role"] for m in row["messages"]],["system","user","assistant","tool","assistant"])
        self.assertEqual(row["messages"][1]["content"],row["question"])
        self.assertEqual(row["final"],"The result is 72.")
        self.assertEqual(row["turns"][1]["text"]," 72.")
        self.assertEqual(row["observation"]["result"],72)
        self.assertEqual(g.call_args_list[0].args[2],"")

    def test_permissions_and_limits(self):
        for text,stop in [("7+5","reply"),("Calculator: div 1 2","malformed"),
                          ("I used a calculator.","reply"),("Calculator: 2**3","malformed")]:
            row=interact(Mock(return_value=dict(text=text,capped=False)),"question","Leaf")
            self.assertEqual(row["stop"],stop)
            self.assertIsNone(row["observation"])
        for enabled,stop in [(True,"limit"),(False,"disabled")]:
            row=interact(Mock(side_effect=[dict(text="Calculator: 2/0",capped=False) for _ in range(2)]),"test","Leaf",enabled)
            self.assertEqual(row["stop"],stop)
        with self.assertRaises(ValueError):
            interact(Mock(),"test","Leaf",False,True)
        with self.assertRaises(ValueError):
            interact(Mock(),"<|im_end|>","Leaf")

    def test_directed(self):
        g=Mock(side_effect=[dict(text=" -2--3",capped=False),dict(text=" 1.",capped=False)])
        self.assertEqual(interact(g,"test","Leaf",True,True)["observation"]["result"],1)
        self.assertEqual(g.call_args_list[0].args[2],MARKER)
        row=interact(Mock(return_value=dict(text="Calculator: 3+5",capped=True)),"test","Leaf")
        self.assertEqual(row["stop"],"incomplete")
        self.assertIsNone(row["observation"])

    def test_wire(self):
        tok=Mock(eos_token_id=0,encode=lambda s,**kw:[ord(s)],decode=lambda ids:chr(ids[0]))
        grammar=Wire(tok)
        for expr in ["-34--67"," 24* 37","0/0","9999+-9999"]:
            for i,char in enumerate(expr):
                self.assertIn(ord(char),grammar.allowed(expr[:i]))
            self.assertIn(0,grammar.allowed(expr))
            request(MARKER+expr)
        self.assertNotIn(ord("1"),grammar.allowed("1000"))
        self.assertNotIn(ord("3"),grammar.allowed("0"))
        self.assertNotIn(0,grammar.allowed("8+"))

    def test_review(self):
        row=dict(user="hello",reference_response="Hello",approved=True,assessment="greeting",
                 checks=dict.fromkeys(CRITERIA,True))
        review=dict(scope="development",reviewer="reviewer",reference_model="reference",families=dict(greeting=row))
        validate(review)
        row["checks"]["intent"]=False
        with self.assertRaises(ValueError):
            validate(review)
        with self.assertRaises(ValueError):
            validate({})
