import unittest
from pathlib import Path
from life09.cases import case,probes
from life09.prepare import orders,SEEDS,read


class Aging(unittest.TestCase):
    def test_visibility(self):
        self.assertEqual(len(list(probes())),96)
        for age in range(1,5):
            def prompt(mode,old='east'):
                return case(15,age,'paper',old,'repeat',mode)['messages']
            self.assertEqual(prompt('fading')==prompt('fading','west'),age>1)
            self.assertEqual(prompt('full')==prompt('fading'),age==1)
            self.assertEqual(prompt('absent')==prompt('fading'),age==4)
            self.assertIn('I shipped',prompt('full')[1]['content'])

    def test_review(self):
        families=read(Path('research/LIFE-09-prompts.json'))['families']
        for key,f in families.items():
            task,mode=key.split('/')
            msg=case(15,2,'ink','west',task,mode)['messages']
            self.assertEqual([x['content'] for x in msg],[f['system'],f['user']])
        for k in SEEDS:
            self.assertEqual([o['day'] for o in orders(k)],list(range(37,45)))
