import unittest
from genesis07.world import initial, cases, lessons
from genesis05.world import parse


class EvidenceTests(unittest.TestCase):
    def test_only_result_changes(self):
        tasks=list(cases('test'))
        for a,b in zip(tasks[::2],tasks[1::2]):
            x,y=initial(a,'plain'),initial(b,'trained')
            self.assertNotEqual(a['target'],b['target'])
            self.assertNotIn(a['wrong'],[a['target'],b['target']])
            if a['kind']=='history':
                self.assertEqual(x[:-1],y[:-1])
                self.assertIn(a['target'],x[-1]['content'])
                self.assertIn(b['target'],y[-1]['content'])
            elif a['kind']!='visible':
                self.assertEqual(x,y)

    def test_training(self):
        rows=list(lessons())
        self.assertEqual(len(rows),48)
        for chat,text in rows:
            name,value=parse(text)
            if chat[-1]['role']=='tool' and 'assigned bin for' in chat[-1]['content']:
                self.assertEqual(name,'place')
                self.assertTrue(chat[-1]['content'].endswith(' is '+value+'.'))
