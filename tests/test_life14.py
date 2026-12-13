import unittest
from life14.prepare import *
from life14.world import *
from life14.library import language,query
from life14.lessons import intended,sandbox,nightly
from life14.study import probes


class Campus(unittest.TestCase):
    def test_review(self):
        f=read(Path('research/LIFE-14-prompts.json'))['families']
        rows=list(lessons())
        self.assertEqual(len(rows),len(f))
        for i,a in enumerate(rows):
            x=f[str(i)]
            self.assertEqual([x['system'],x['user']],[m['content'] for m in a['messages']])
            self.assertEqual(a['turn']['text'],x['reference_response'])
            self.assertIn(x['reference_response'],list(language()))

    def test_campus(self):
        c=campus(34)
        self.assertEqual(len(c),32)
        self.assertEqual(len(query(c,EXAMPLE,'red')),4)
        self.assertEqual(len(query(c,EXAMPLE,'red tag')),2)
        for day in range(53,57):
            jobs=day_orders(c,day)
            self.assertNotEqual(jobs[0]['target'],jobs[1]['target'])
            for o in jobs:
                ep=episode(o,sandbox(),[],c,lambda _,i:dict(text=intended(o,i)))
                self.assertTrue(ep['rows'][-1]['done'])
                self.assertEqual(len(list(nightly(dict(jobs=[ep])))),len(ep['rows'])+1)
                t=episode(o,sandbox(),[],c,lambda _,i:dict(text=intended(o,i)),'test')
                self.assertEqual(t['rows'][0]['result']['status'],'disconnected')

    def test_pairs(self):
        c=campus(44)
        pairs={}
        for stage in range(52,57):
            for o,m,mode in probes(c,stage):
                if mode=='test':
                    pairs.setdefault(o['key'],[]).append(message(o,m,[],mode))
        self.assertEqual(len(pairs),8)
        for a,b in pairs.values():
            self.assertEqual(a,b)
