import unittest
from pathlib import Path
import tempfile
from evoroom.server import RoomApp
from evoroom.vision import build_user_text
from evoroom.world import LAYOUTS, make_layout, step_episode, parse_action, save_replay


class EvoRoomTests(unittest.TestCase):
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

    def test_mentor_tip_reaches_agent_and_is_saved_in_trace(self):
        class FakeVision:
            def decode_image(self, data):
                return None, b"frame"

            def act(self, image, goal_text, **kwargs):
                self.kwargs = kwargs
                return {
                    "text": "turn_left",
                    "mentor_tip": kwargs["mentor_tip"],
                    "model_arm": kwargs["model_arm"],
                }

        vision = FakeVision()
        app = RoomApp(vision=vision)
        tip = "Search the surroundings before moving."

        app.vision_step("frame-data", mentor_tip=tip, model_arm="08-lineage-trained")

        self.assertEqual(vision.kwargs["mentor_tip"], tip)
        self.assertEqual(vision.kwargs["model_arm"], "08-lineage-trained")
        self.assertEqual(app.ep.trace[0]["meta"]["mentor_tip"], tip)
        self.assertEqual(app.ep.trace[0]["meta"]["model_arm"], "08-lineage-trained")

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
