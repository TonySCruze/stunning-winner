import unittest
from genesis09.world import cases,lessons,initial,transition,practice
from genesis05.train import call


class Terminal(unittest.TestCase):
    def test_credit(self):
        for c in practice():
            chat=initial(c,'plain')
            self.assertIn('Confirmed',chat[-1]['content'])
            for text,status in [('Done','done'),(call('place',c['target']),'extra')]:
                self.assertEqual(transition(chat,c,dict(text=text,ended=True))[0],status)

    def test_splits(self):
        self.assertEqual(len(list(lessons())),30)
        self.assertEqual(len(list(cases('test'))),20)
        for c in cases('test'):
            self.assertTrue(all(c['user']!=chat[1]['content'] for chat,_,_ in lessons()))
            if c['kind']=='history':
                self.assertIn(c['target'],initial(c,'plain')[-1]['content'])
