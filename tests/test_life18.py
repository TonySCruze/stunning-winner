import unittest
from life18.prepare import *
from life18.world import adjust,metrics,practice,day


class Recovery(unittest.TestCase):
    def test_review(self):
        validate()

    def test_recovery(self):
        cards=campus(2511)
        o=order(cards,30,'plant',0)
        self.assertEqual(o['tag'],'blue')
        bad=intended(dict(o,tag='red'),1)
        turns=[intended(o,0),bad,intended(o,1),intended(o,2)]
        for level in (0,1,2):
            ep=episode('alder',o,sandbox(),[],cards,level,lambda _,i:dict(text=turns[i]))
            self.assertEqual(ep['rows'][1]['signs'],[True,False,True])
            self.assertEqual(adjust(ep),level)
            self.assertEqual(metrics(ep)['assisted'],bool(level))
            self.assertTrue(metrics(ep)['recovery'])
            user=ep['rows'][2]['messages'][1]['content']
            self.assertIn('Plant tag: blue',user)
            self.assertIn('red tag',user)
            self.assertEqual('These differ' in user,level==2)
            self.assertIn('08:10',user)
            self.assertIn('ACTIONS REMAINING\n8',user)
            clean=episode('alder',o,sandbox(),[],cards,level,lambda _,i:dict(text=intended(o,i)))
            self.assertEqual(adjust(clean),max(0,level-1))
            fail=episode('alder',o,sandbox(),[],cards,level,lambda _,i:dict(text=bad))
            self.assertEqual(len(fail['rows']),10)
            self.assertEqual(adjust(fail),min(2,level+1))

    def test_lucky(self):
        cards=campus(2511)
        o=order(cards,30,'plant',0)
        ep=episode('alder',o,sandbox(),[],cards,2,lambda _,i:dict(text=intended(o,2)))
        self.assertTrue(metrics(ep)['done'])
        self.assertFalse(metrics(ep)['clean'])
        self.assertEqual(adjust(ep),2)
