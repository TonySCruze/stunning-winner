import unittest
from life15.prepare import *
from life15.campus import *
from life14.library import language


class Rehearsal(unittest.TestCase):
    def test_review(self):
        rows=list(lessons())
        f=read(Path('research/LIFE-15-prompts.json'))['families']
        self.assertEqual(len(rows),114)
        self.assertEqual(len(rows),len(f))
        for i,a in enumerate(rows):
            x=f[str(i)]
            self.assertEqual([x['system'],x['user']],[m['content'] for m in a['messages']])
            self.assertEqual(a['turn']['text'],x['reference_response'])
            self.assertIn(x['reference_response'],list(language()))

    def test_local_credit(self):
        cards=catalog(ROOMS*2,COLORS,LEVELS*2,ROOMS*2)
        o,mem=practice(cards,33,'plant',0)
        def outcomes(seq):
            ep=episode(o,sandbox(),mem,cards,lambda _,i:dict(text=intended(o,seq[i])))
            return [a['success'] for a in credit(ep)]
        self.assertEqual(outcomes([0,1,1]),[True,True,False])
        self.assertEqual(outcomes([1,0,0]),[False,True,False])
        self.assertEqual(outcomes([0,1,2]),[True,True,True])

    def test_matching(self):
        k='willow'
        log=prior(k)
        b=batches(log,k)
        n=len(experiences(log[-1]))
        self.assertEqual(len(b['replay']),n+12)
        self.assertEqual(len(b['recent']),n+12)
        self.assertEqual(b['recent'][:n],b['replay'][:n])
        self.assertEqual(b,batches(log,k))
