import unittest
from life11.tasks import cases,case,MODES
from life11.prepare import read,Path


class Feedback(unittest.TestCase):
    def test_review(self):
        families=read(Path('research/LIFE-11-prompts.json'))['families']
        for c in cases('dev'):
            self.assertEqual(c['messages'],families[c['source']+'/'+c['mode']]['messages'])

    def test_reversal(self):
        for source in ('ask_customer','recall','lookup','question'):
            for mode in MODES if source in ('ask_customer','recall') else ('original',):
                a,b=[str(case(21,'ink',room,source,mode)['messages']) for room in ('west','east')]
                self.assertEqual(a==b,source in ('lookup','question'))
                self.assertEqual(a.replace('west room','east room'),b)
