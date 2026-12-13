import unittest
from life19.study import *


class Reconsider(unittest.TestCase):
    def test_review(self):
        validate()

    def test_credit_resets(self):
        for ep in recoveries('willow'):
            a,b=ep['rows'][:2]
            self.assertTrue(a['joint'])
            self.assertFalse(a['success'])
            self.assertEqual(a['factor'],1)
            for history,scale in (([a],2),([a,b],1)):
                self.assertEqual(credit(history,a['turn']['text'],[True,False],False,False)['factor'],scale)
            self.assertTrue(metrics(ep)['recovery'])
            self.assertTrue(metrics(ep)['evidence'])

    def test_split(self):
        v=levels_for(dict(levels=dict(Greenhouse=1,Depot=2)))
        v['team']=0
        self.assertEqual(v,dict(plant=1,team=0,stamp=2))

    def test_retry(self):
        cards=campus(2610)
        o=order(cards,40,'plant',0)
        flags=[]
        def act(msg,i,f):
            flags.append(f)
            return dict(text=wrong(o) if i<2 else intended(o,2))
        ep=episode('alder',o,sandbox(),[],cards,0,act)
        self.assertEqual(flags,[False,True,True])
        self.assertEqual([a['factor'] for a in ep['rows']],[1,2,0.25])
