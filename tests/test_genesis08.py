import unittest
from genesis08.world import initial,cases,advance,lessons
from genesis05.train import call


class MatchedTests(unittest.TestCase):
    def test_stop(self):
        c=list(cases('dev'))[-1]
        chat=initial(c,'plain')
        for text,event in [('Done.','done'),(call('lookup','pens'),'extra'),('Done or not','extra')]:
            self.assertEqual(advance(chat,c,dict(text=text,ended=True))[0],event)

    def test_matched(self):
        rows=list(lessons())
        self.assertEqual(len(rows),48)
        for i in range(0,48,8):
            targets=[t for _,t in rows[i:i+8]]
            self.assertEqual(len(set(targets)),3)
            self.assertEqual(targets.count('Done'),1)
            self.assertEqual(targets.count(targets[0]),4)
