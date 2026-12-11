import unittest
from sequence5.config import *
from sequence5.data import cases,NAMES
from sequence5.design import schedule,memory_for,request,request_key
from sequence5.score import analyze,feasible
class SequenceTests(unittest.TestCase):
 def test_rosters_and_isolation(self):
  names=[]
  for phase in WORLDS:
   for w in WORLDS[phase]:
    facts,controls=cases(phase,w); self.assertEqual(len(facts),8); self.assertEqual(len(controls),4)
    names+=list(NAMES[phase][w]); self.assertTrue(all(r['teach']!=r['question'] for r in facts))
    for s in range(5):
     for i in range(12):
      mem=memory_for(facts,i,s); self.assertEqual(bool(mem),i<2*s)
      if mem: self.assertEqual(mem[0]['content'],facts[i]['teach'])
  self.assertEqual(len(names),len(set(names)))
 def test_replay_only_from_earlier_lessons(self):
  for s in range(1,5):
   a=schedule('combined',s); b=schedule('continued',s)
   self.assertEqual(len(a),32); self.assertEqual(len(b),32)
   self.assertEqual(a[::2],b[::2]); self.assertTrue(all(0<=i<2*s for i in a))
   if s>1: self.assertTrue(all(i<2*(s-1) for i in a[1::2]))
   else: self.assertEqual(a,b)
  self.assertEqual(schedule('frozen',4),[])
 def test_cache_separates_weights_context_and_seed(self):
  base=request_key(request('a',[],'q',1))
  for r in (request('b',[],'q',1),request('a',[],'q',2),request('a',[],'r',1),request('a',[{'role':'user','content':'lesson'}],'q',1)):
   self.assertNotEqual(base,request_key(r))
 def rows(self):
  return [dict(world=w,arm=a,stage=s,i=i,target='x',bare={'credit':False,'text':'none'},system={'credit':False,'text':'none'}) for w in range(3) for a in ARMS for s in range(5) for i in range(12)]
 def test_requires_replication_and_net_late_gain(self):
  rows=self.rows(); self.assertFalse(analyze(rows)['passed'])
  for w in (0,1):
   for r in rows:
    if r['world']==w and r['arm']=='combined' and ((r['stage']>=1 and r['i']==0) or (r['stage']==4 and r['i']==6)): r['bare']['credit']=True
  a=analyze(rows); self.assertTrue(a['passed']); self.assertEqual(a['worlds_passed'],2)
  for r in rows:
   if r['world']==1: r['bare']['credit']=False
  self.assertFalse(analyze(rows)['passed'])
 def test_old_losses_and_control_intrusions_counted(self):
  rows=self.rows()
  for r in rows:
   if r['world']==0 and r['arm']=='combined':
    if r['stage']==1 and r['i']==0: r['bare']['credit']=True
    if r['stage']==2 and r['i']==8: r['bare']['text']='x'
  a=analyze(rows)['worlds']['0']['arms']['combined']['stages'][2]
  self.assertEqual(a['old_lost'],1); self.assertEqual(a['control_label_intrusions'],1)
