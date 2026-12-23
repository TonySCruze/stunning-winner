import unittest
from genesis10.world import practice,paired_chat,reward,call,lessons
from genesis10.choose import rank


class Feedback(unittest.TestCase):
    def test_pair(self):
        rows=list(practice())
        self.assertEqual(len(rows),12)
        self.assertEqual(len(list(lessons())),36)
        for p,s in zip(rows[::2],rows[1::2]):
            self.assertEqual(paired_chat(p),paired_chat(s)[:-2])
            for text,sign in [('Done',-1),(call('place',p['target']),1)]:
                row=dict(text=text,ended=True)
                self.assertEqual(reward(p,row)[2],sign)
                self.assertEqual(reward(s,row)[2],-sign)
            self.assertEqual(reward(p,dict(text=call('place',p['wrong']),ended=True))[2],-1)

    def test_rank(self):
        good=dict(placed=7,done=2,pairs=5,attempts=12,premature=0)
        self.assertGreater(rank(good),rank(dict(good,premature=1)))
