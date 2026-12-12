import unittest
from life08.tools import invoke,language
from life08.world import fade,stamp,live_day,replay,orders
from life08.neural import branches


class Depot(unittest.TestCase):
    def test_registry(self):
        stock=dict(ink=1,paper=0)
        calls=list(language())
        self.assertEqual(len(calls),5)
        self.assertEqual(invoke(calls[0],stock,set())['status'],'denied')
        for bad in ['{}',calls[0]+' extra',calls[0].replace('east','north'),
                    calls[0].replace('deliver','delete'),calls[0].replace('"ink"','"ink","item":"paper"')]:
            self.assertNotEqual(invoke(bad,stock)['status'],'shipped')
        self.assertEqual(stock['ink'],1)
        self.assertEqual(invoke(calls[0],stock)['status'],'shipped')
        self.assertEqual(invoke(calls[0],stock)['status'],'unavailable')
        self.assertEqual(invoke(calls[-1],stock)['stock']['ink'],0)
        self.assertEqual(branches([[1,2],[1,3]],[1]),[2,3])

    def test_expiry(self):
        old=dict(day=29,done=False,item='ink',events=['east'])
        mem=[old]
        for day,size in [(30,4),(31,3),(32,2)]:
            mem=fade(mem,day)
            self.assertEqual(len(mem[0]),size)
        self.assertEqual(fade(mem,33),[])
        self.assertEqual(old['events'],['east'])
        self.assertEqual(stamp(32),'2031-02-01')

    def test_replay(self):
        state=dict(day=28,stock={'ink':0,'paper':0},memory=[])
        o=orders('willow')[0]
        row=live_day(o,state,lambda _:dict(text=list(language())[-1]))
        self.assertEqual(replay(o,state,row)['stock'][o['item']],2)
        self.assertIn('inventory',row['attempts'][1]['messages'][1]['content'])
        row['closing']['day']=0
        with self.assertRaises(AssertionError):
            replay(o,state,row)

    def test_personal_voice(self):
        from life08.world import summary,episode
        for result,phrase in [(dict(status='inventory'),'checked inventory.'),
                              (dict(status='shipped',item='ink',destination='east'),'shipped ink to the east room.')]:
            row=dict(order=dict(day=36,item='ink'),attempts=[dict(result=result,done=True)])
            old=episode(row,legacy=True)
            self.assertIn('08:00 I '+phrase,summary(old,37))
            self.assertIn('08:00 You '+phrase,summary(old,37,legacy=True))
            self.assertEqual(episode(row)['events'],['08:00 I '+phrase])
