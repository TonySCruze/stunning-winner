import unittest
from life10.world import *
from life10.prepare import read,Path


class Tools(unittest.TestCase):
    def test_review(self):
        mem=[dict(day=13,item='ink',done=True),dict(day=14,item='ink',done=True,events=['08:00 I shipped ink to the west room.'])]
        for kind,f in read(Path('research/LIFE-10-prompts.json'))['families'].items():
            o=dict(kind=kind,past=14 if kind in ('changed','repeat') else 13 if kind=='faded' else None,
                   day=15,item='ink',room='east',knows=True)
            acts=[]
            if kind in ('faded','reply'):
                raw=Call(name='recall' if kind=='faded' else 'ask_customer',arguments={}).model_dump_json()
                acts=[dict(turn=dict(text=raw),result=dict(**invoke(raw,{},mem,o),order='open'))]
            self.assertEqual([m['content'] for m in messages(o,mem,acts)],[f['system'],f['user']])
            self.assertIn(f['reference_response'],list(language()))

    def test_tools(self):
        mem=[dict(day=10,item='ink',done=True,events=['08:00 I shipped ink to the west room.'])]
        o=dict(past=10,knows=False,room='east')
        for age in range(1,5):
            raw=Call(name='recall',arguments={}).model_dump_json()
            r=invoke(raw,{},fade(mem,10+age),dict(o,day=10+age))
            self.assertEqual('west' in r['record'],age==1)
            self.assertEqual('No surviving' in r['record'],age==4)
        self.assertNotIn('east',invoke(Call(name='ask_customer',arguments={}).model_dump_json(),{},[],o)['reply'])
        self.assertEqual(invoke(Call(name='recall',arguments={'day':10}).model_dump_json(),{},[],o)['status'],'invalid_arguments')
        self.assertEqual(len(list(language())),7)
