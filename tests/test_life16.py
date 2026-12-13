import unittest
from copy import deepcopy
from life16.practice import run_practice,order,training
from life14.world import campus
from life14.lessons import intended,sandbox
from life14.library import Call
from life16.review import examples
from life16.prepare import read,Path


class Practice(unittest.TestCase):
    def test_review(self):
        f=read(Path('research/LIFE-16-prompts.json'))['families']
        for k,(msg,ref) in examples().items():
            self.assertEqual([x['content'] for x in msg],[f[k]['system'],f[k]['user']])
            self.assertEqual(ref,f[k]['reference_response'])

    def test_reset_and_credit(self):
        cards=campus(47)
        state=dict(**sandbox(),day=60,memory=[])
        o=order(cards,36,'team',0)
        log=[dict(day=36,closing=state,jobs=[dict(order=o,rows=[dict(done=False)])])]
        old=deepcopy((log,cards))
        def act(msg,attempt,i):
            if not attempt and i:
                return dict(text=Call(name='deliver',arguments=dict(item='ink',destination='east' if o['target']=='west' else 'west')).model_dump_json())
            return dict(text=intended(o,i))
        sim=run_practice(log,[],cards,act)
        a,b=[e['rows'] for e in sim['attempts']]
        self.assertEqual([r['reward'] for r in a+b],[1,-1,-1,1,1])
        self.assertEqual((log,cards),old)
        self.assertEqual(b[0]['stock'],state['stock'])
        self.assertIn('Feedback -1',b[0]['messages'][1]['content'])
        self.assertTrue(all(r['source']=='simulation' for r in a+b))

    def test_tag_credit(self):
        cards=campus(47)
        o=order(cards,36,'plant',1)
        log=[dict(day=36,closing=dict(**sandbox(),day=60),jobs=[dict(order=o,rows=[dict(done=False)])])]
        sim=run_practice(log,[],cards,lambda msg,a,i:dict(text=intended(o,[1,0,1][i])))
        self.assertEqual([r['reward'] for r in sim['attempts'][0]['rows']],[-1,1,1])
