import unittest
from genesis06.world import cases,lessons,initial,TRAIN
from genesis05.world import parse


class Judgment(unittest.TestCase):
    def test_balance(self):
        rows=list(lessons())
        self.assertEqual(len(rows),48)
        decision=[parse(t)[0] for chat,t in rows if 'assigned bin for' not in chat[-1]['content']]
        self.assertEqual((decision.count('lookup'),decision.count('place')),(16,16))

    def test_blind_pairs(self):
        tasks=list(cases('test'))
        self.assertEqual(len(tasks),12)
        for a,b in zip(tasks[::2],tasks[1::2]):
            self.assertNotEqual(a['target'],b['target'])
            self.assertNotIn(a['parcel'],dict(TRAIN))
            self.assertEqual(initial(a,'plain')==initial(b,'trained'),a['kind']!='visible')
