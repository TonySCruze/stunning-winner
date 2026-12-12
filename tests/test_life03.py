import unittest
from life03.world import day,orders,replay
from life03.study import objective

class Daily(unittest.TestCase):
    def test_direction(self):
        import torch
        for ok in (False,True):
            p=torch.tensor(-.4,requires_grad=True)
            objective(torch,p,ok).backward()
            self.assertEqual(p.grad.item()<0,ok)

    def test_previous_failure(self):
        a,b=list(orders('willow'))[:2]
        act=lambda _:dict(text='Send ink to west',capped=False)
        old=day(a,{},None,act)
        stock=replay(a,{},None,old)
        new=day(b,stock,old,act)
        self.assertEqual(new['attempts'][0]['messages'][0]['content'].count('still open'),2)
        with self.assertRaises(AssertionError):
            replay(b,stock,None,new)
