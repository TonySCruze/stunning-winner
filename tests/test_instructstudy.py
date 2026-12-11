import unittest
from instructstudy.data import dataset,TASKS,validate
from instructstudy.learning import parse,build_memory
from instructstudy.score import accuracy

class InstructStudyTests(unittest.TestCase):
    def test_parse_invalids_and_boundaries(self):
        self.assertEqual(parse(' Yes, indeed.'), ' yes')
        self.assertEqual(parse('NO.'), ' no')
        self.assertEqual(parse('Yesterday'), ' invalid')
        self.assertEqual(parse('I think yes'), ' invalid')
        self.assertEqual(parse(''), ' invalid')
    def test_split_and_memory(self):
        d=dataset(1073)
        sets=[{r['number'] for r in d[s][TASKS[0]]} for s in ('experience','development','test')]
        self.assertTrue(all(n>400 for group in sets for n in group))
        self.assertFalse(sets[0]&sets[1] or sets[0]&sets[2] or sets[1]&sets[2])
        self.assertTrue(all({r['target'] for r in x}=={' yes',' no'} for x in build_memory(d['experience']).values()))
    def test_invalid_counts_as_incorrect(self):
        rows=[{'target':' yes','predicted':' invalid'}, {'target':' no','predicted':' no'}]
        self.assertEqual(accuracy({'scores':{TASKS[0]:rows}},TASKS[0]),.5)
