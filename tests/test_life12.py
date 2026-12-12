import unittest
from life12.prepare import read,Path
from life12.world import *


class Foundation(unittest.TestCase):
    def test_training(self):
        rows=list(lessons())
        self.assertEqual(len(rows),44)
        for a in rows:
            self.assertNotIn('invalid',a['result']['status'])
        for key,f in read(Path('research/LIFE-12-prompts.json'))['families'].items():
            a=rows[int(key)]
            self.assertEqual([m['content'] for m in a['messages']],[f['system'],f['user']])
            self.assertEqual(a['turn']['text'],f['reference_response'])

    def test_hidden(self):
        for o in cases('dev'):
            def run(room):
                order=dict(o,room=room)
                return episode(order,lambda msg,i:dict(text=call(PLAN[o['kind']][i],order)))['rows']
            a,b=run('east'),run('west')
            if o['past'] or o['kind']=='missing':
                self.assertEqual(a[0]['messages'],b[0]['messages'])
                self.assertNotEqual(a[-1]['messages'],b[-1]['messages'])
            if o['kind']=='faded':
                self.assertEqual(a[1]['messages'],b[1]['messages'])
            self.assertTrue(a[-1]['result']['done'] and b[-1]['result']['done'])
