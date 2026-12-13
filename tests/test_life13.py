import unittest
from life13.prepare import read,Path
from life13.world import *
from life13.library import language,catalog


class Library(unittest.TestCase):
    def test_review(self):
        rows=list(lessons())
        self.assertEqual(len(rows),76)
        families=read(Path('research/LIFE-13-prompts.json'))['families']
        self.assertEqual(len(families),len(rows))
        for i,a in enumerate(rows):
            f=families[str(i)]
            self.assertEqual([f['system'],f['user']],[m['content'] for m in a['messages']])
            self.assertEqual(f['reference_response'],a['turn']['text'])
            self.assertIn(f['reference_response'],list(language()))

    def test_pairing(self):
        orders=list(cases('train'))
        for a,b in zip(orders[::2],orders[1::2]):
            if not a['key']:
                continue
            def play(o):
                return episode(o,lambda _,i:dict(text=call(PLAN[o['kind']][i],o)))['rows']
            l,r=play(a),play(b)
            self.assertEqual(l[0]['messages'],r[0]['messages'])
            self.assertNotEqual(l[1]['messages'],r[1]['messages'])
            self.assertIn('east room',l[0]['result']['record'])
            self.assertIn('west room',r[0]['result']['record'])
            self.assertTrue(l[-1]['result']['done'] and r[-1]['result']['done'])

    def test_scope(self):
        o=dict(indexes=[0,1])
        stock=dict(paper=2)
        for tool in TOOLS:
            for args in ({},{'query':'purple'},{'query':'red','destination':'west'}):
                raw=Call(name=tool,arguments=args).model_dump_json()
                self.assertEqual(invoke(raw,stock,[],o)['status'],'invalid_arguments')
        self.assertEqual(stock,dict(paper=2))
        self.assertIn('east',catalog(0,1)['red'][TOOLS[0]])
        self.assertIn('west',catalog(0,1)['red'][TOOLS[1]])
