import unittest
from ruletransfer.design import training, probes, scene, WORLDS

class TransferDesign(unittest.TestCase):
    def test_probes_are_disjoint_and_choice_is_counterbalanced(self):
        for world in (*WORLDS["dev"], *WORLDS["test"]):
            evaluation = {q for _,q,_ in probes(world)}
            for arm in ("target","related"):
                for stage in (1,2):
                    rows=list(training(world,arm,stage))
                    self.assertEqual(len(rows),32)
                    self.assertFalse(evaluation.intersection(q for q,_ in rows))
            outcomes=[a for k,_,a in probes(world) if k=="transfer"]
            self.assertEqual(sum(outcomes)*2,len(outcomes))

    def test_both_hops_change_answer(self):
        for task in ("target","box"):
            self.assertNotEqual(scene(0,0,0,task,0)[1],scene(0,0,0,task,2)[1])
            self.assertNotEqual(scene(0,0,0,task,0)[1],scene(0,0,0,task,4)[1])
