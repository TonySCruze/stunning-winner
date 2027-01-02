import math
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from autoresearch.budget import stop_tree
from autoresearch.prompt_review import validate as validate_prompt_review
from autoresearch.genesis24_budget import Genesis24Budget
from autoresearch.runner import read
from evoroom.render import _cross, _dot, _norm3, render_eye
from evoroom.vision import format_episode_history
from genesis22.model import SYSTEM_PROMPT, parse_response
from genesis24.engine import predict, require_t4
from genesis24.prepare import PROMPTS, _prompt_bindings, curriculum_records
from genesis24.rooms import (
    DEV_PROBE_SEEDS,
    DEV_SEEDS,
    PROTECTED_PROBE_SEEDS,
    PROTECTED_SEEDS,
    TRAIN_SEEDS,
    development_probes,
    protected_probes,
    training_examples,
    trajectory,
    visibility_class,
)


def _rendered_target_pixels(ep, target):
    agent = ep.agent
    yaw, pitch = math.radians(agent.yaw_deg), math.radians(agent.pitch_deg)
    forward = (
        -math.sin(yaw) * math.cos(pitch),
        math.sin(pitch),
        -math.cos(yaw) * math.cos(pitch),
    )
    z_axis = _norm3(tuple(-value for value in forward))
    x_axis = _norm3(_cross((0.0, 1.0, 0.0), z_axis))
    y_axis = _cross(z_axis, x_axis)
    eye = (agent.x, agent.y + 0.12, agent.z)
    focal = 112 / math.tan(math.radians(34))
    projected = []
    for dx in (-target.size / 2, target.size / 2):
        for dy in (-target.size / 2, target.size / 2):
            for dz in (-target.size / 2, target.size / 2):
                point = (target.x + dx, target.y + dy, target.z + dz)
                offset = tuple(point[i] - eye[i] for i in range(3))
                camera = (_dot(offset, x_axis), _dot(offset, y_axis), _dot(offset, z_axis))
                depth = -camera[2]
                if depth > 0.1:
                    projected.append((
                        112 + focal * camera[0] / depth,
                        112 - focal * camera[1] / depth,
                    ))
    if not projected:
        return 0
    left = max(0, int(min(x for x, _ in projected)) - 2)
    top = max(0, int(min(y for _, y in projected)) - 2)
    right = min(224, int(max(x for x, _ in projected)) + 3)
    bottom = min(224, int(max(y for _, y in projected)) + 3)
    if right <= left or bottom <= top:
        return 0
    pixels = render_eye(ep).crop((left, top, right, bottom)).convert("RGB").tobytes()
    if target.color == "red":
        matches = lambda r, g, b: r > 75 and r > g * 1.7 and r > b * 1.7
    elif target.color == "blue":
        matches = lambda r, g, b: b > 70 and b > r * 1.4 and b > g * 1.15
    elif target.color == "green":
        matches = lambda r, g, b: g > 65 and g > r * 1.25 and g > b * 1.15
    else:
        matches = lambda r, g, b: r > 90 and g > 55 and r > b * 1.5 and g > b * 1.25
    return sum(
        matches(*pixels[index:index + 3])
        for index in range(0, len(pixels), 3)
    )


class Genesis24Tests(unittest.TestCase):
    def test_stop_tree_accepts_an_already_gone_process_group(self):
        child = Mock()
        child.pid = 123
        with (
            patch("autoresearch.budget.os.name", "posix"),
            patch("autoresearch.budget.signal.SIGKILL", 9, create=True),
            patch(
                "autoresearch.budget.os.killpg",
                side_effect=ProcessLookupError,
                create=True,
            ),
        ):
            self.assertTrue(stop_tree(child))
        child.wait.assert_called_once_with(timeout=5)

    def test_failed_budget_stage_confirms_process_tree_before_unlock(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            logs = root / "logs"
            logs.mkdir()
            budget = Genesis24Budget(root / "study", logs)
            child = Mock()
            child.poll.return_value = 1
            child.returncode = 1
            with (
                patch.object(budget, "check"),
                patch("autoresearch.genesis24_budget.subprocess.Popen", return_value=child),
                patch("autoresearch.genesis24_budget.stop_tree", return_value=True) as stop_tree,
            ):
                with self.assertRaisesRegex(SystemExit, "FAILED tests"):
                    budget.stage("tests", "unittest", "discover")
            stop_tree.assert_called_once_with(child)
            self.assertTrue(budget.tree_exit_confirmed)

    @patch("torch.cuda.is_available", return_value=False)
    def test_training_runtime_refuses_local_cpu(self, _cuda_available):
        with self.assertRaisesRegex(RuntimeError, "connected CUDA T4"):
            require_t4()

    def test_seed_rosters_are_disjoint_and_practice_teacher_completes(self):
        rosters = (
            set(TRAIN_SEEDS),
            set(DEV_SEEDS),
            set(DEV_PROBE_SEEDS),
            set(PROTECTED_SEEDS),
            set(PROTECTED_PROBE_SEEDS),
        )
        self.assertTrue(all(
            not left.intersection(right)
            for index, left in enumerate(rosters)
            for right in rosters[index + 1:]
        ))
        for seed in TRAIN_SEEDS:
            rows = trajectory(seed, "practice")
            self.assertLessEqual(len(rows), 24)
            self.assertEqual(rows[-1]["answer"], "done")
            self.assertTrue(rows[-1]["ep"].goal_type == "block_in_bin")
            self.assertTrue(all(
                row["answer"] in ("turn_left", "turn_right")
                for row in rows if row["stage"] in ("search", "revisit")
            ))

    def test_curriculum_reserves_hidden_target_search_and_recovery(self):
        examples = training_examples()
        self.assertEqual(len(examples), 32)
        roles = Counter(row["curriculum_role"] for row in examples)
        self.assertEqual(roles["initial_search"], 8)
        self.assertEqual(roles["feedback_recovery"], 8)
        self.assertEqual(roles["stage_balanced"], 16)
        search = [row for row in examples if row["curriculum_role"] == "initial_search"]
        self.assertEqual(Counter(row["answer"] for row in search), {
            "turn_left": 4,
            "turn_right": 4,
        })
        self.assertEqual({row["seed"] for row in search}, set(TRAIN_SEEDS))
        for row in examples:
            self.assertEqual(row["split"], "practice")
            self.assertIn(row["seed"], TRAIN_SEEDS)
        for row in (row for row in examples if row["recovery"]):
            history = format_episode_history(row["ep"].trace)
            self.assertIn("simulated agent:", history)
            self.assertIn("rejected", history)
            self.assertIn("feedback:", history)

    def test_search_and_prior_view_probes_have_separate_labels(self):
        for probes, search_seeds, memory_seeds in (
            (development_probes(), DEV_PROBE_SEEDS[:4], DEV_PROBE_SEEDS[4:]),
            (protected_probes(), PROTECTED_PROBE_SEEDS[:4], PROTECTED_PROBE_SEEDS[4:]),
        ):
            self.assertEqual(len(probes), 8)
            self.assertEqual([row["seed"] for row in probes[:4]], list(search_seeds))
            self.assertEqual([row["seed"] for row in probes[4:]], list(memory_seeds))
            self.assertEqual(
                [visibility_class(row["ep"], row["prior_states"]) for row in probes],
                ["not_yet"] * 4 + ["earlier"] * 4,
            )
            self.assertTrue(all(row["answer"] in ("turn_left", "turn_right") for row in probes))
            for row in probes[4:]:
                self.assertEqual(len(row["prior_states"]), 2)

    def test_visibility_labels_match_target_pixels_in_renderer(self):
        for probes in (development_probes(), protected_probes()):
            for row in probes[:4]:
                target = next(obj for obj in row["ep"].objects if obj.id == row["ep"].target_block)
                self.assertEqual(_rendered_target_pixels(row["ep"], target), 0)
            for row in probes[4:]:
                target = next(obj for obj in row["ep"].objects if obj.id == row["ep"].target_block)
                self.assertGreater(
                    _rendered_target_pixels(row["prior_states"][0], target),
                    0,
                )
                self.assertEqual(_rendered_target_pixels(row["ep"], target), 0)

    def test_prompt_review_binds_only_development_builders(self):
        review = read(PROMPTS)
        validate_prompt_review(review)
        self.assertEqual(
            set(_prompt_bindings(review)),
            {"search-before-action", "use-prior-view"},
        )

    def test_curriculum_records_preserve_all_selected_practice_states(self):
        records = curriculum_records()
        self.assertEqual(len(records), 32)
        self.assertEqual(sum(row["role"] == "initial_search" for row in records), 8)
        self.assertEqual(sum(row["recovery"] for row in records), 8)
        self.assertTrue(all(row["split"] == "practice" for row in records))
        self.assertTrue(all(len(row["frame_sha256"]) <= 3 for row in records))
        self.assertTrue(all(
            all(len(value) == 64 for value in row["frame_sha256"])
            for row in records
        ))

    def test_reference_response_parser_rejects_non_scan_actions_as_search_labels(self):
        search = next(row for row in training_examples() if row["curriculum_role"] == "initial_search")
        parsed = parse_response(search["response"])
        self.assertTrue(parsed["format_valid"])
        self.assertIn(parsed["action"], ("turn_left", "turn_right"))
        self.assertFalse(parse_response("Action: look")["format_valid"])

    def test_predict_passes_structured_genesis22_system_prompt(self):
        probe = development_probes()[0]
        fake_result = {
            "text": (
                "Observation: I have not seen the yellow block yet.\n"
                "Next: Turn left to inspect the room.\n"
                "Action: turn_left"
            ),
            "ended": True,
            "tokens": 20,
            "inputs": 100,
            "visual_tokens": 49,
            "image_count": 1,
        }
        with (
            patch("genesis24.engine.render_eye", return_value=object()),
            patch("genesis24.engine.predict_vision", return_value=dict(fake_result)) as mock_predict,
        ):
            result = predict(object(), object(), probe["ep"], [], "search-trained")
        self.assertEqual(mock_predict.call_args.kwargs.get("system_prompt"), SYSTEM_PROMPT)
        self.assertTrue(result["format_valid"])
        self.assertEqual(result["action"], "turn_left")


if __name__ == "__main__":
    unittest.main()
