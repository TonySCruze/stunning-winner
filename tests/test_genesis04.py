import unittest
from genesis04.prepare import cases
from genesis04.score import meaning
from genesis04.study import final


class CandidateTests(unittest.TestCase):
    def test_pairs(self):
        dev = {q for _,_,q,_ in cases('dev')}
        pairs = {}
        for k,i,q,t in cases('test'):
            self.assertNotIn(q,dev)
            pairs.setdefault((k,i),set()).add(t)
        self.assertEqual([len(v) for v in pairs.values()],[2]*8)

    def test_final_only(self):
        self.assertEqual(final([1,2,3,4,5],True,2,[4,5]),([3],True,4))
        self.assertEqual(final([1,4,2,3],True,2,[4,5]),([],True,2))
        self.assertEqual(final([1,3],True,2,[4,5]),([],False,2))
        self.assertEqual(final([1,5,4],False,2,[4,5]),([1],True,2))

    def test_unambiguous(self):
        self.assertTrue(meaning('The key.', 'key'))
        self.assertFalse(meaning('key or pin', 'key'))
