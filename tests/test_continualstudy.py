import unittest
from continualstudy.design import schedule,STEPS
from continualstudy.score import feasible,analyze
from continualstudy.data import cases
class ContinualTests(unittest.TestCase):
 def rows(self):
  return [dict(arm=a,stage=s,i=i,system={'credit':False},bare={'credit':False}) for a in ('frozen','combined','continued') for s in range(3) for i in range(6)]
 def credit(self,rows,stage,i):
  next(r for r in rows if r['arm']=='combined' and r['stage']==stage and r['i']==i)['bare']['credit']=True
 def test_acquisition_and_retention_gate(self):
  rows=self.rows(); self.assertFalse(feasible(rows))
  self.credit(rows,1,0); self.assertTrue(feasible(rows)); self.assertFalse(analyze(rows)['passed'])
  self.credit(rows,2,0); self.assertFalse(analyze(rows)['passed'])
  self.credit(rows,2,2); self.assertTrue(analyze(rows)['passed'])
  next(r for r in rows if r['arm']=='frozen' and r['stage']==0 and r['i']==0)['bare']['credit']=True
  self.assertFalse(feasible(rows)); self.assertFalse(analyze(rows)['passed'])
 def test_update_matching(self):
  self.assertEqual(schedule('frozen',2),[])
  self.assertEqual(schedule('combined',1),schedule('continued',1))
  for a in ('combined','continued'):
   for s in (1,2): self.assertEqual(len(schedule(a,s)),STEPS)
  self.assertEqual(schedule('combined',2).count(0),8)
  self.assertEqual(schedule('continued',2).count(0),0)
 def test_fresh_lesson_entities(self):
  from matchedstudy.data import cases as old
  groups=[{r[0] for r in fn(phase)[0]} for fn in (cases,old) for phase in ('dev','test')]
  for i,g in enumerate(groups):
   for h in groups[i+1:]: self.assertFalse(g&h)
