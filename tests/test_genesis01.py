import unittest
from genesis01.choose import *


class Genesis(unittest.TestCase):
    def test_pairs(self):
        self.assertFalse({c['user'] for c in cases('dev')} & {c['user'] for c in cases('test')})
        for split,n in [('dev',8),('test',16)]:
            groups=defaultdict(set)
            for c in cases(split):
                groups[c['pair']].add(c['answer'])
            self.assertEqual(len(groups),n)
            self.assertTrue(all(len(v)==2 for v in groups.values()))

    def test_no_partial_pair(self):
        rows=[dict(case=c,output=c['answer'] if not c['side'] else 'wrong',limit=False) for c in cases('dev')]
        self.assertEqual(analyze(rows,'dev')['pairs'],0)
        for r in rows:
            r.update(output=r['case']['answer']+'.\nother',limit=True)
        self.assertEqual(analyze(rows,'dev')['pairs'],8)
        self.assertEqual(analyze(rows,'dev')['extra'],16)
        rows[0].update(output=rows[0]['case']['answer'])
        self.assertEqual(analyze(rows,'dev')['pairs'],7)
