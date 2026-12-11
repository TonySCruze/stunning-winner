import unittest
from matchedstudy.design import ARMS,memory_for,schedule
from matchedstudy.data import cases,credit
from matchedstudy.score import analyze
class MatchedTests(unittest.TestCase):
 def test_retrieval_only_uses_taught_exchanges(self):
  for phase in ('dev','test'):
   rows,_=cases(phase)
   for stage in range(3):
    for i in range(6):
     memory=memory_for(rows,i,stage)
     self.assertEqual(bool(memory),i<2*stage)
     if memory:
      self.assertEqual(memory[0]['content'],rows[i][0])
      self.assertNotEqual(memory[0]['content'],rows[i][2])
 def test_schedules(self):
  self.assertEqual(schedule('frozen',2),[])
  self.assertEqual(schedule('combined',1),schedule('continued',1))
  self.assertEqual(schedule('combined',2),[2,0,3,1,2,0,3,1])
  self.assertEqual(schedule('continued',2),[2,2,3,3,2,2,3,3])
 def test_fresh_entities(self):
  dev,_=cases('dev'); test,_=cases('test')
  self.assertFalse({r[1] for r in dev}&{r[1] for r in test})
 def test_tie_and_vacuous_retention_cannot_pass(self):
  rows=[dict(arm=a,stage=s,i=i,system={'credit':i<4},bare={'credit':False}) for a in ARMS for s in range(3) for i in range(6)]
  result=analyze(rows)
  self.assertEqual(result['training_added_correct'],0)
  self.assertFalse(result['passed'])
  self.assertEqual(result['retention']['combined']['bare']['earlier_credited'],0)
