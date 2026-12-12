import unittest
from life04.study import prompts
from life04.choose import curve


class Destination(unittest.TestCase):
    def test_swap(self):
        a=dict(messages=[dict(content='Task\nRed team: west. Blue team: east.\nYesterday: west.')],
               turn=dict(ids=[1,2,3,4],input_tokens=5))
        d=dict(order=dict(team='red',roster={'red':'west'}),attempts=[a,a])
        c,=prompts([d],True)
        self.assertEqual(c['messages'][0]['content'],'Task\nRed team: east. Blue team: west.\nYesterday: west.')
        self.assertEqual(c['room'],'east')
        self.assertEqual(len(list(prompts([d],False))),2)

    def test_other_mass(self):
        s=dict(east=.1,west=.3,margin=-1.1,top=42)
        data=dict(cases=[dict(room=t,retry=0) for t in ['east','west']],rows=[[s,s]],east=1)
        self.assertAlmostEqual(curve(data)[0]['correct'],.2)
