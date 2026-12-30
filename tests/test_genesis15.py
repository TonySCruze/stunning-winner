"""Prospective deterministic checks for GENESIS-15."""
import unittest
from unittest.mock import patch
import torch
from genesis15.world import jobs,begin,teacher,apply,classify,call
from genesis15.interaction import generate,rollouts,rollout_score
from genesis15.engine import keep,protected_indices


class Genesis15Tests(unittest.TestCase):
    def test_generate_moves_tokenizer_tensors_to_model_device(self):
        class Encoding(dict):
            __getattr__ = dict.__getitem__

            def to(self, device):
                self.device = device
                return self

        class FakeTokenizer:
            eos_token_id = 1
            pad_token_id = 0

            def __init__(self):
                self.encoding = None

            def __call__(self, prompts, **kwargs):
                self.encoding = Encoding(
                    input_ids=torch.tensor([[3, 4] for _ in prompts]),
                    attention_mask=torch.ones((len(prompts), 2), dtype=torch.long),
                )
                return self.encoding

            def convert_tokens_to_ids(self, token):
                return 2

            def decode(self, ids):
                return "response"

        class FakeParameter:
            device = torch.device("cuda")

        class FakeModel:
            def parameters(self):
                return iter((FakeParameter(),))

            def eval(self):
                return self

            def generate(self, **inputs):
                return torch.tensor([[3, 4, 5] for _ in inputs["input_ids"]])

        model = FakeModel()
        tokenizer = FakeTokenizer()
        rows = generate(model, tokenizer, ["prompt"])

        self.assertEqual(tokenizer.encoding.device, torch.device("cuda"))
        self.assertEqual(rows[0]["text"], "response")

    def test_failed_histories_can_be_recovered(self):
        for job in jobs("dev"):
            s,chat=begin(job)
            for _ in range(4):
                answer=teacher(s)
                self.assertEqual(classify(s,answer,True),"correct")
                s,_=apply(s,chat,answer,True)
                if s.ended:
                    break
            self.assertTrue(s.placed and s.ended)

    def test_bad_inspection_does_not_change_state(self):
        job=next(jobs("dev"))
        s,chat=begin(job)
        after,event=apply(s,chat,call("inspect","shipment"),True)
        self.assertEqual(after,s)
        self.assertEqual(event,"rejected")
        self.assertIn("Inspection failed",chat[-1]["content"])

    def test_batched_rollouts_preserve_order_and_feedback(self):
        js=list(jobs("dev"))[:3]
        sizes=[]
        def predict(model,tok,contexts,batch_size):
            sizes.append(len(contexts))
            return [dict(text=teacher(s),ended=True,tokens=1,inputs=1,prompt="",
                         outcome=classify(s,teacher(s),True)) for s,_ in contexts]
        with patch("genesis15.interaction.predict",side_effect=predict):
            traces=rollouts(None,None,js,4)
        self.assertEqual(sizes[0],3)
        for j,t in zip(js,traces,strict=True):
            self.assertTrue(rollout_score(j,t)["completed"])

    def test_continuation_limits(self):
        base=dict(goal=dict(correct=6,premature=0),retention=dict(correct=6),
                  retention14=dict(correct=6))
        cand=dict(goal=dict(correct=5,premature=1),retention=dict(correct=5),
                  retention14=dict(correct=5))
        self.assertTrue(keep(base,base,cand))
        cand["retention14"]["correct"]=4
        self.assertFalse(keep(base,base,cand))

    def test_rollout_roster_size(self):
        self.assertEqual(len(set(protected_indices())),9)
        self.assertTrue(all(0<=i<30 for i in protected_indices()))
