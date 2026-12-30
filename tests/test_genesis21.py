import io
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import torch
from genesis21.model import (
    ARMS,
    TRAIN,
    SEED,
    adapter,
    build_prompt,
    device_info,
    resolve_device,
    restore,
    runtime_info,
    state,
    predict_vision,
)
from genesis21.engine import RAM_LIMIT
from genesis21.rooms import (
    PRACTICE_ROOMS, DEV_ROOMS, EVAL_ROOMS, PROTECTED_ROOMS,
    trajectory, training_examples, probe_states,
)


class Genesis21Tests(unittest.TestCase):
    def test_prediction_accepts_mapping_tokenizer_output(self):
        class FakeTokenizer:
            eos_token_id = 1
            pad_token_id = 0

            def __call__(self, prompt, **kwargs):
                return {
                    "input_ids": torch.tensor([[5, 99]]),
                    "attention_mask": torch.tensor([[1, 1]]),
                }

            def convert_tokens_to_ids(self, token):
                return 2

            def decode(self, ids, skip_special_tokens):
                return "turn_left"

        class FakeModel(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.anchor = torch.nn.Parameter(torch.zeros(1))
                self.config = SimpleNamespace(image_token_id=99)

            def generate(self, input_ids, **kwargs):
                return torch.cat((input_ids, torch.tensor([[7]])), dim=1)

        with (
            patch(
                "genesis21.model.preprocess_image_sequence",
                return_value=(
                    torch.zeros((1, 1)),
                    torch.zeros((1, 3), dtype=torch.long),
                    1,
                ),
            ),
            patch("genesis21.model.build_prompt", return_value="prompt"),
        ):
            result = predict_vision(
                FakeModel(),
                FakeTokenizer(),
                img=object(),
                goal_text="goal",
                feedback="Ready.",
                holding=None,
            )

        self.assertEqual(result["inputs"], 2)
        self.assertEqual(result["text"], "turn_left")

    def test_device_selection_is_explicit_and_cpu_default(self):
        self.assertEqual(str(resolve_device()), "cpu")
        self.assertEqual(device_info(resolve_device())["accelerator"], None)
        with self.assertRaisesRegex(ValueError, "Unsupported EvoMind device"):
            resolve_device("mps")
        if not torch.cuda.is_available():
            with self.assertRaisesRegex(RuntimeError, "CUDA was requested"):
                resolve_device("cuda")

    def test_lora_checkpoint_state_round_trips_on_cpu(self):
        class TinyAdapter(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.projection = torch.nn.Linear(3, 2)

        source = TinyAdapter()
        saved = state(source)
        self.assertTrue(saved)
        self.assertTrue(all(value.device.type == "cpu" for value in saved.values()))

        buffer = io.BytesIO()
        torch.save({"adapter": saved}, buffer)
        buffer.seek(0)
        loaded = torch.load(buffer, map_location="cpu", weights_only=True)["adapter"]
        target = TinyAdapter()
        restore(target, loaded)
        for name, parameter in adapter(source).items():
            self.assertTrue(torch.equal(parameter, adapter(target)[name]))
        self.assertEqual(runtime_info(target)["device"], "cpu")

    @unittest.skipUnless(torch.cuda.is_available(), "CUDA is unavailable")
    def test_cpu_adapter_state_restores_onto_cuda_model(self):
        class TinyAdapter(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.projection = torch.nn.Linear(3, 2)

        source = TinyAdapter().cuda()
        saved = state(source)
        target = TinyAdapter().cuda()
        restore(target, saved)
        for name, parameter in adapter(source).items():
            self.assertTrue(torch.equal(parameter, adapter(target)[name]))

    def test_roster_and_limits(self):
        self.assertEqual(len(ARMS), 4)
        self.assertEqual(len(TRAIN), 2)
        self.assertEqual(SEED, 4021)
        self.assertEqual(RAM_LIMIT, int(10.5 * 1024 ** 3))

    def test_teacher_solves_all_rooms_and_splits_isolated(self):
        all_rooms = tuple(dict.fromkeys(PRACTICE_ROOMS + DEV_ROOMS + EVAL_ROOMS))
        for rid in all_rooms:
            traj = trajectory(rid)
            self.assertTrue(len(traj) >= 2)
            self.assertEqual(traj[-1]["answer"], "done")
        train_ids = {r["room_id"] for r in training_examples()}
        self.assertTrue(train_ids.issubset(set(PRACTICE_ROOMS)))
        self.assertTrue(train_ids.isdisjoint(set(DEV_ROOMS)))
        self.assertTrue(train_ids.isdisjoint(set(PROTECTED_ROOMS)))

    def test_curriculum_covers_all_action_phases(self):
        ex = training_examples()
        self.assertEqual(len(ex), 24)
        acts = {r["answer"] for r in ex}
        for need in ("turn_left", "turn_right", "move_forward", "pick_up", "drop", "press", "done"):
            self.assertIn(need, acts, f"Missing action {need}")
        ps = probe_states(EVAL_ROOMS)
        self.assertEqual(len(ps), 16)
        self.assertEqual(sum(p["split"] == "protected" for p in ps), 8)

    def test_candidate_prompt_includes_optional_mentor_tip(self):
        class FakeTokenizer:
            def apply_chat_template(self, messages, **kwargs):
                user_text = messages[1]["content"][1]["text"]
                image_count = sum(item["type"] == "image" for item in messages[1]["content"])
                return f"{'<|image_pad|>' * image_count}\n{user_text}"

        prompt = build_prompt(
            FakeTokenizer(),
            "Find the red block.",
            "Ready.",
            None,
            49,
            mentor_tip="Search before moving.",
            episode_history="1. manual: turn_right -> accepted; feedback: Turned right.; goal not met.",
        )

        self.assertIn("Mentor tip: Search before moving.", prompt)
        self.assertIn("Episode history", prompt)
        self.assertIn("Turned right.", prompt)
        self.assertEqual(prompt.count("<|image_pad|>"), 49)

    def test_temporal_prompt_keeps_images_in_order_and_expands_each(self):
        class FakeTokenizer:
            def apply_chat_template(self, messages, **kwargs):
                content = messages[1]["content"]
                image_count = sum(item["type"] == "image" for item in content)
                user_text = next(item["text"] for item in content if item["type"] == "text")
                return f"{'<|image_pad|>' * image_count}\n{user_text}"

        prompt = build_prompt(
            FakeTokenizer(),
            "Find the yellow block.",
            "Turned left.",
            None,
            147,
            system_prompt="Use the visual sequence.",
            image_count=3,
        )

        self.assertEqual(prompt.count("<|image_pad|>"), 147)
        self.assertIn("3 frames in chronological order", prompt)
        self.assertIn("the final frame is the current view", prompt)
