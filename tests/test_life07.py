from unittest import TestCase
from life07.tasks import cases,metrics


class History(TestCase):
    def test_control(self):
        tasks=list(cases('dev'))
        for key,hits,tracking in [('room',2,0),('old',0,2)]:
            turns=[dict(text='Send tape to '+(r[key] or r['room']),capped=False) for r in tasks]
            m=metrics(tasks,turns)
            self.assertEqual(m['tracking'],tracking)
            self.assertEqual(m['conflict']['hits'],hits)
            self.assertEqual(m['none']['hits'],2)
        self.assertEqual(len({r['messages'][1]['content'].split('Today')[-1] for r in tasks}),2)
