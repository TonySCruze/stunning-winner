import unittest
from genesis02.choose import *


class Foundation(unittest.TestCase):
    def test_composition(self):
        validate()
        for split,n in [('dev',20),('test',48),('train',160)]:
            rows=list(cases(split))
            self.assertEqual(len(rows),n)
            for a,b in zip(rows[::2],rows[1::2]):
                self.assertEqual(a['pair'],b['pair'])
                self.assertNotEqual(a['answer'],b['answer'])

    def test_marks(self):
        c=next(x for x in cases('train') if x['skill']=='relevance')
        for output,expected in [('Ada has the coin.',(True,False)),('Ben has the coin.',(False,False)),
                                ('Lamp',(False,True)),('coin',(True,True)),('not coin',(False,False))]:
            self.assertEqual(marks(dict(case=c,output=output,limit=False)),expected)
