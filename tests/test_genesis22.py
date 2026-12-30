import unittest
from collections import Counter
from copy import deepcopy
import math

from autoresearch.prompt_review import validate as validate_prompt_review
from autoresearch.runner import read
from evoroom.render import _cross, _dot, _norm3, render_eye
from evoroom.vision import format_episode_history
from genesis22.model import classify_observation, parse_response
from genesis22.prepare import PROMPTS, _prompt_bindings, curriculum_records
from genesis22.rooms import (
    DEV_SEEDS,
    PROTECTED_SEEDS,
    PROTECTED_PROBE_SEEDS,
    TRAIN_SEEDS,
    development_probes,
    protected_probes,
    _target,
    build_room,
    training_examples,
    trajectory,
    visible_in_view,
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


class Genesis22Tests(unittest.TestCase):
    def test_procedural_teacher_completes_each_split_without_seed_overlap(self):
        self.assertTrue(set(TRAIN_SEEDS).isdisjoint(DEV_SEEDS))
        self.assertTrue(set(TRAIN_SEEDS).isdisjoint(PROTECTED_SEEDS))
        self.assertTrue(set(DEV_SEEDS).isdisjoint(PROTECTED_SEEDS))

        for split, seeds in (
            ("practice", TRAIN_SEEDS),
            ("dev", DEV_SEEDS),
            ("protected", PROTECTED_SEEDS),
        ):
            for seed in seeds:
                rows = trajectory(seed, split)
                self.assertLessEqual(len(rows), 24)
                self.assertEqual(rows[-1]["answer"], "done")
                self.assertTrue(rows[-1]["ep"].goal_type == "block_in_bin")

    def test_training_curriculum_balances_actions_and_keeps_failure_feedback(self):
        examples = training_examples()
        self.assertEqual(len(examples), 32)
        self.assertEqual(sum(row["recovery"] for row in examples), 4)
        self.assertTrue(all(row["split"] == "practice" for row in examples))
        self.assertTrue({row["seed"] for row in examples}.issubset(set(TRAIN_SEEDS)))
        counts = Counter(row["answer"] for row in examples)
        for action in ("turn_left", "turn_right", "move_forward", "pick_up", "drop", "done"):
            self.assertGreaterEqual(counts[action], 2)

        recovery = next(row for row in examples if row["recovery"])
        history = format_episode_history(recovery["ep"].trace)
        self.assertIn("simulated agent:", history)
        self.assertIn("rejected", history)
        self.assertIn("feedback:", history)

    def test_development_and_protected_probes_separate_search_from_memory(self):
        for probes, seeds in (
            (development_probes(), DEV_SEEDS),
            (protected_probes(), PROTECTED_PROBE_SEEDS),
        ):
            self.assertEqual(len(probes), 8)
            self.assertEqual({row["seed"] for row in probes[:4]}, set(seeds[:4]))
            self.assertEqual({row["seed"] for row in probes[4:]}, set(seeds[4:8] if len(seeds) > 4 else seeds))
            self.assertEqual(
                [visibility_class(row["ep"], row["prior_states"]) for row in probes],
                ["not_yet"] * 4 + ["earlier"] * 4,
            )
            for row in probes[4:]:
                self.assertEqual(len(row["prior_states"]), 2)

    def test_response_parser_and_visibility_labels_are_strict(self):
        parsed = parse_response(
            "Observation: I have not seen the yellow block yet.\n"
            "Next: Inspect another part of the room.\n"
            "Action: turn_left"
        )
        self.assertTrue(parsed["format_valid"])
        self.assertEqual(parsed["action"], "turn_left")
        self.assertFalse(parse_response("Action: look")["format_valid"])
        self.assertFalse(parse_response("Observation: lost\nAction: look")["format_valid"])
        self.assertEqual(classify_observation(parsed["observation"]), "not_yet")
        self.assertEqual(classify_observation("I saw it in an earlier view."), "earlier")
        self.assertEqual(classify_observation("I can see it now."), "current")

    def test_visibility_memory_tracks_the_same_target_after_pickup(self):
        for seed in TRAIN_SEEDS:
            ep = build_room(seed, "practice")
            block = next(obj for obj in ep.objects if obj.id == ep.target_block)
            bin_obj = next(obj for obj in ep.objects if obj.id == ep.target_bin)
            for yaw in range(360):
                ep.agent.yaw_deg = float(yaw)
                if visible_in_view(ep, block) and not visible_in_view(ep, bin_obj):
                    previous = deepcopy(ep)
                    ep.agent.holding = ep.target_block
                    self.assertEqual(visibility_class(ep, (previous,)), "not_yet")
                    return
        self.fail("No practice layout isolates a visible block from its bin")

    def test_visibility_labels_match_rendered_search_and_memory_frames(self):
        for probes in (development_probes(), protected_probes()):
            for row in probes[:4]:
                target = _target(row["ep"])
                with self.subTest(seed=row["seed"], split=row["split"], view="search"):
                    self.assertEqual(_rendered_target_pixels(row["ep"], target), 0)
            for row in probes[4:]:
                target = _target(row["ep"])
                prior_counts = [
                    _rendered_target_pixels(state, target)
                    for state in row["prior_states"]
                ]
                with self.subTest(seed=row["seed"], split=row["split"], view="memory"):
                    self.assertTrue(any(count > 0 for count in prior_counts))
                    self.assertEqual(_rendered_target_pixels(row["ep"], target), 0)

    def test_protected_probes_are_independent_of_rollout_seeds(self):
        self.assertTrue(set(PROTECTED_PROBE_SEEDS).isdisjoint(PROTECTED_SEEDS))
        self.assertTrue(set(PROTECTED_PROBE_SEEDS).isdisjoint(TRAIN_SEEDS))
        self.assertTrue(set(PROTECTED_PROBE_SEEDS).isdisjoint(DEV_SEEDS))

    def test_reviewed_prompt_fixtures_bind_to_actual_dev_builders(self):
        review = read(PROMPTS)
        validate_prompt_review(review)
        self.assertEqual(set(_prompt_bindings(review)), {"spatial-search", "spatial-memory"})

    def test_training_manifest_binds_only_practice_frames(self):
        records = curriculum_records()
        self.assertEqual(len(records), 32)
        self.assertTrue(all(row["split"] == "practice" for row in records))
        self.assertTrue(all(len(row["frame_sha256"]) <= 3 for row in records))
        self.assertTrue(any(len(row["frame_sha256"]) == 3 for row in records))
        self.assertTrue(all(
            len(set(row["frame_sha256"])) >= 1
            and all(len(value) == 64 for value in row["frame_sha256"])
            for row in records
        ))


if __name__ == "__main__":
    unittest.main()
