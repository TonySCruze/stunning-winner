import unittest
from pathlib import Path
import tempfile
from unittest.mock import patch
from evoroom.server import RoomApp
from evoroom.vision import VisionEngine, build_user_text, format_episode_history
from evoroom.world import LAYOUTS, make_layout, step_episode, parse_action, save_replay


class EvoRoomTests(unittest.TestCase):
    def test_browser_lineage_loader_explicitly_uses_cpu(self):
        from genesis21.model import BASE, MLP

        model = object()
        tokenizer = object()
        with (
            patch("autoresearch.runner.read", return_value={"parent": "base", "mlp": "mlp"}),
            patch(
                "autoresearch.runner.digest",
                side_effect=lambda path: "base" if Path(path) == BASE else "mlp",
            ),
            patch(
                "genesis21.model.load",
                return_value=(model, tokenizer, {"total": 123}),
            ) as load,
        ):
            engine = VisionEngine()
            engine.load("08-lineage-base")

        load.assert_called_once_with("08-lineage-base", None, device="cpu")
        self.assertIs(engine.model, model)

    def test_layouts_and_splits(self):
        splits = {lid: make_layout(lid).split for lid in LAYOUTS}
        self.assertEqual(splits["practice-1"], "practice")
        self.assertEqual(splits["dev-1"], "dev")
        self.assertEqual(splits["protected-1"], "protected")

    def test_parse_actions(self):
        self.assertEqual(parse_action("move_forward")[0], "move_forward")
        self.assertEqual(parse_action("Action: pick up")[0], "pick_up")
        self.assertEqual(parse_action("say hello toy"), ("say", "hello toy"))
        self.assertEqual(parse_action("gibberish")[0], "invalid")

    def test_mentor_tip_is_optional_prompt_context(self):
        base = "Goal: find the block\nHolding: nothing\nLast feedback: Ready."
        self.assertEqual(build_user_text("find the block", last_feedback="Ready."), base)
        self.assertEqual(
            build_user_text("find the block", last_feedback="Ready.", mentor_tip="  Look around first.  "),
            f"{base}\nMentor tip: Look around first.",
        )

    def test_episode_history_includes_actor_action_feedback_and_goal_status(self):
        app = RoomApp(vision=object())
        app.step("drop")

        history = format_episode_history(app.ep.trace)

        self.assertIn("1. manual: drop -> rejected", history)
        self.assertIn("feedback: Not holding anything.", history)
        self.assertIn("goal not met", history)
        self.assertIn("Episode history", build_user_text("goal", episode_history=history))

    def test_mentor_tip_and_episode_history_reach_agent_and_replay(self):
        from PIL import Image

        class FakeVision:
            def decode_image(self, data):
                return Image.new("RGB", (1, 1)), b"frame"

            def act(self, image, goal_text, **kwargs):
                self.kwargs = kwargs
                return {
                    "text": "turn_left",
                    "mentor_tip": kwargs["mentor_tip"],
                    "model_arm": kwargs["model_arm"],
                    "episode_history_steps": kwargs["episode_history"].count("\n") + 1,
                }

        vision = FakeVision()
        app = RoomApp(vision=vision)
        tip = "Search the surroundings before moving."
        app.step("drop")

        app.vision_step("frame-data", mentor_tip=tip, model_arm="08-lineage-trained")

        self.assertEqual(vision.kwargs["mentor_tip"], tip)
        self.assertEqual(vision.kwargs["model_arm"], "08-lineage-trained")
        self.assertIn("Not holding anything.", vision.kwargs["episode_history"])
        self.assertEqual(app.ep.trace[0]["raw"], "drop")
        self.assertEqual(app.ep.trace[1]["meta"]["mentor_tip"], tip)
        self.assertEqual(app.ep.trace[1]["meta"]["model_arm"], "08-lineage-trained")
        self.assertEqual(app.ep.trace[1]["meta"]["episode_history_steps"], 1)

    def test_vision_steps_receive_only_the_two_previous_frames(self):
        from PIL import Image

        class FakeVision:
            def decode_image(self, data):
                return Image.new("RGB", (1, 1), color=(len(data) * 10, 20, 30)), data.encode()

            def act(self, image, goal_text, **kwargs):
                self.prior_counts.append(len(kwargs["prior_images"]))
                return {"text": "turn_left", "model_arm": "stock"}

            def __init__(self):
                self.prior_counts = []

        vision = FakeVision()
        app = RoomApp(vision=vision)
        for frame in ("frame-1", "frame-2", "frame-3", "frame-4"):
            app.vision_step(frame)

        self.assertEqual(vision.prior_counts, [0, 1, 2, 2])
        self.assertEqual(len(app.frame_history), 2)

        app.reset("practice-1")
        self.assertEqual(app.frame_history, [])

    def test_structured_self_report_is_logged_but_only_action_is_executed(self):
        from PIL import Image

        class FakeVision:
            def decode_image(self, data):
                return Image.new("RGB", (1, 1)), b"frame"

            def act(self, image, goal_text, **kwargs):
                return {
                    "text": (
                        "Observation: I have not seen the red block yet.\n"
                        "Next: Inspect another part of the room.\n"
                        "Action: turn_left"
                    ),
                    "action": "turn_left",
                    "format_valid": True,
                    "model_arm": "spatial-three-frame",
                }

        app = RoomApp(vision=FakeVision())
        app.vision_step("frame-data", model_arm="spatial-three-frame")

        entry = app.ep.trace[0]
        self.assertEqual(entry["raw"], "turn_left")
        self.assertIn("Observation: I have not seen", entry["meta"]["text"])
        self.assertEqual(entry["action"], "turn_left")

    def test_protected_episode_is_not_saved_as_replay(self):
        app = RoomApp(vision=object())
        app.ep = make_layout("protected-1")

        with patch("evoroom.server.save_replay") as save:
            app.step("done")

        save.assert_not_called()

    def test_button_goal_and_replay(self):
        ep = make_layout("practice-2")
        btn = next(o for o in ep.objects if o.id == "green_button")
        ep.agent.x, ep.agent.z = btn.x, btn.z + 0.6
        r1 = step_episode(ep, "press")
        self.assertTrue(r1["ok"])
        self.assertTrue(r1["state"]["goal_met"])
        r2 = step_episode(ep, "done")
        self.assertTrue(r2["state"]["done"])
        self.assertTrue(r2["state"]["success"])
        with tempfile.TemporaryDirectory() as tmp:
            p = save_replay(ep, Path(tmp))
            self.assertTrue(p.is_file())

    def test_block_in_bin_goal(self):
        ep = make_layout("practice-1")
        red = next(o for o in ep.objects if o.id == "red_block")
        bn = next(o for o in ep.objects if o.id == "blue_bin")
        ep.agent.x, ep.agent.z = red.x, red.z + 0.5
        self.assertTrue(step_episode(ep, "pick_up")["ok"])
        ep.agent.x, ep.agent.z = bn.x, bn.z + 0.55
        ep.agent.yaw_deg = 0.0
        self.assertTrue(step_episode(ep, "drop")["ok"])
        self.assertTrue(step_episode(ep, "done")["state"]["success"])
