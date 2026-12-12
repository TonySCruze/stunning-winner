import unittest
from life06.tasks import cases,judge


class Components(unittest.TestCase):
    def test_controls(self):
        q,d,c,*_=cases('dev')
        def hit(row,text):
            return judge(row,dict(text=text,capped=False))['correct']
        self.assertTrue(hit(q,'The red team is in the east room.'))
        for x in ['Not east','east or west','Send ink to east','Blue is east']:
            self.assertFalse(hit(q,x))
        self.assertTrue(hit(c,'Ship ink to room east.'))
        self.assertFalse(hit(d,'Send paper to east'))
        self.assertNotIn('Red team: east',d['messages'][1]['content'])
        self.assertEqual(c['messages'][1]['content'].split('Today')[0],d['messages'][1]['content'].split('Today')[0])
