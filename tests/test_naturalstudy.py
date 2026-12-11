import unittest
from naturalstudy.data import dataset,TASKS,validate
from naturalstudy.evaluate import parse
from naturalstudy.learning import build_memory
from naturalstudy.score import accuracy

class NaturalStudyTests(unittest.TestCase):
 def test_subjects_and_memory_are_isolated(self):
  d=dataset(1201)
  for task in TASKS:
   groups=[{r['number'] for r in d[split][task]} for split in ('experience','development','test')]
   self.assertFalse(groups[0]&groups[1] or groups[0]&groups[2] or groups[1]&groups[2])
   self.assertTrue({r['number'] for r in build_memory(d['experience'])[task]} <= groups[0])
 def test_parser_preserves_ambiguity(self):
  self.assertEqual(parse('animal_sounds','A frog makes a croaking sound.'),'croak')
  self.assertEqual(parse('object_colors','A ruby is red.'),'red')
  self.assertEqual(parse('object_colors','It is not red.'),'unclassified')
  self.assertEqual(parse('object_colors','Red or green.'),'unclassified')
  self.assertEqual(parse('object_colors','I have no idea.'),'unclassified')
 def test_unclassified_is_counted(self):
  score={'scores':{'opposites':[{'target':' dry','predicted':'unclassified'},{'target':' empty','predicted':'empty'}]}}
  self.assertEqual(accuracy(score,'opposites'),.5)
