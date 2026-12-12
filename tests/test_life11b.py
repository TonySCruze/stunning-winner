import unittest
from life11b.tasks import tasks,episode,Call
from life11b.prepare import read,Path


class Teaching(unittest.TestCase):
    def test_demo(self):
        review=read(Path('research/LIFE-11B-prompts.json'))
        for c in tasks('dev'):
            f=review['families'][c['source']+'/'+c['mode']]
            self.assertEqual([f['system'],f['user']],[m['content'] for m in c['messages']])
            calls=iter([Call(name=c['wanted'],arguments={}),Call(name='deliver',arguments=dict(item='ink',destination='west'))])
            row=episode(c,lambda _:dict(text=next(calls).model_dump_json()))
            self.assertIn('west room',row[1]['messages'][1]['content'])
            self.assertEqual(row[-1]['result']['status'],'shipped')
