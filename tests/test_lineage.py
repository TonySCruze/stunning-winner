import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from lineage.engine import Lineage, Policy, decision
from lineage.store import Store


class FakeBackend:
    """Deterministic state fixture, with failures injected before a decision."""
    signature = {"name": "fixture-v1"}
    parameters = 2

    def __init__(self, mode="normal"):
        self.mode = mode
        self.calls = 0

    def validate_training(self, config):
        if config.get("steps") != 1:
            raise ValueError("Fixture requires one step")

    def validate(self, path):
        json.loads(Path(path).read_text())

    def train(self, parent, experiences, config, work):
        self.calls += 1
        if self.mode == "exit":
            os._exit(0)
        if self.mode == "fail":
            raise RuntimeError("Training failed")
        state = json.loads(Path(parent).read_text())
        for row in experiences:
            if "probe" in row:
                raise AssertionError("Evaluation leaked into training")
            state[row["question"].replace("teach ", "ask ")] = row["answer"]
        if config.get("forget"):
            state.pop(config["forget"], None)
        output = Path(work) / "candidate.json"
        output.write_text(json.dumps(state))
        return output, {"steps": 1}

    def evaluate(self, path, probes):
        state = json.loads(Path(path).read_text())
        return {p["id"]: {"text": state.get(p["question"], "unknown"),
                           "correct": state.get(p["question"]) in p["expected"]} for p in probes}


def experience(name):
    return dict(id=name, question=f"teach {name}", answer=f"yes-{name}", source="fixture",
                verified=True, probe=dict(question=f"ask {name}", expected=[f"yes-{name}"]))


class LineageTests(unittest.TestCase):
    def setUp(self):
        self.directory = self.enterContext(TemporaryDirectory())
        self.root = Path(self.directory) / "organism"
        self.backend = FakeBackend()
        self.lineage = Lineage(self.root, self.backend)
        initial = Path(self.directory) / "parent.json"
        initial.write_text(json.dumps({"ask control": "yes"}))
        self.lineage.create(initial, [dict(question="ask control", expected=["yes"])])
        self.lineage.remember(experience("a"))

    def cycle(self, request="first", ids=("a",), **config):
        return self.lineage.cycle(request, ids, Policy(), dict(steps=1, **config))

    def test_accepted_generations_survive_restart(self):
        first = self.cycle()
        self.assertEqual(first["status"], "accepted")
        self.lineage = Lineage(self.root, FakeBackend())
        self.lineage.remember(experience("b"))
        second = self.cycle("second", ("b",))
        self.assertEqual(second["status"], "accepted")
        self.assertEqual(second["parent"], first["checkpoint"])
        state = self.lineage.store.read()
        self.assertEqual(len(state["generations"]), 3)
        self.assertEqual(state["accepted_experiences"], ["a", "b"])
        self.assertEqual(second["decision"]["changes"]["old"]["retained"], ["experience-a"])

    def test_rejection_preserves_accepted_parent(self):
        first = self.cycle()
        self.lineage.remember(experience("b"))
        result = self.cycle("loss", ("b",), forget="ask a")
        self.assertEqual(result["status"], "rejected")
        self.assertEqual(result["decision"]["changes"]["old"]["lost"], ["experience-a"])
        self.assertEqual(self.lineage.recover()["active"], first["checkpoint"])
        self.assertTrue(self.lineage.store.checkpoint(result["checkpoint"]).exists())

    def test_failures_are_durable_and_retry_is_idempotent(self):
        original = self.lineage.store.read()["active"]
        self.backend.mode = "fail"
        result = self.cycle()
        self.assertEqual(result["status"], "failed")
        self.assertIn("Training failed", result["error"])
        self.backend.mode = "normal"
        self.assertEqual(self.cycle()["status"], "failed")
        self.assertEqual(self.backend.calls, 1)
        self.assertEqual(self.lineage.store.read()["active"], original)

    def test_accepted_request_does_not_train_twice(self):
        self.cycle()
        self.cycle()
        self.assertEqual(self.backend.calls, 1)
        with self.assertRaises(ValueError):
            self.cycle(learning_rate=.1)

    def test_process_exit_releases_lock_and_recovers(self):
        code = (
            "import sys; sys.path.insert(0, 'tests'); "
            "from test_lineage import FakeBackend; "
            "from lineage.engine import Lineage, Policy; "
            "Lineage(sys.argv[1], FakeBackend('exit')).cycle('crashed', ['a'], Policy(), {'steps':1})"
        )
        subprocess.run([sys.executable, "-c", code, str(self.root)], check=True, timeout=30)
        self.assertEqual(self.lineage.store.read()["candidates"]["crashed"]["status"], "running")
        result = self.lineage.recover()
        self.assertEqual(result["interrupted"], ["crashed"])
        self.assertEqual(self.lineage.store.read()["candidates"]["crashed"]["status"], "failed")
        self.assertEqual(self.cycle()["status"], "accepted")

    def test_parallel_writer_is_rejected(self):
        with self.lineage.store.writer():
            with self.assertRaises(OSError):
                with Store(self.root).writer():
                    self.fail("Second writer acquired the lineage")

    def test_atomic_state_write_preserves_previous_record(self):
        before = self.lineage.store.manifest.read_bytes()
        with patch("lineage.store.os.replace", side_effect=OSError("Interrupted write")):
            with self.assertRaises(OSError):
                self.lineage.remember(experience("b"))
        self.assertEqual(self.lineage.store.manifest.read_bytes(), before)

    def test_checkpoint_corruption_blocks_training(self):
        state = self.lineage.store.read()
        self.lineage.store.checkpoint(state["active"]).write_bytes(b"corrupt")
        with self.assertRaises(ValueError):
            self.cycle()
        self.assertEqual(self.backend.calls, 0)

    def test_experience_immutable_and_split_isolated(self):
        changed = experience("a")
        changed["answer"] = "different"
        with self.assertRaises(ValueError):
            self.lineage.remember(changed)
        overlap = experience("b")
        overlap["question"] = "ask a"
        with self.assertRaises(ValueError):
            self.lineage.remember(overlap)
        unverified = experience("c")
        unverified["verified"] = False
        with self.assertRaises(ValueError):
            self.lineage.remember(unverified)

    def test_policy_loss_budget_is_explicit(self):
        probes = [dict(id="new", kind="new"), dict(id="old", kind="old")]
        parent = {"new": {"correct": False}, "old": {"correct": True}}
        child = {"new": {"correct": True}, "old": {"correct": False}}
        self.assertFalse(decision(parent, child, probes, Policy())["accepted"])
        self.assertTrue(decision(parent, child, probes, Policy(maximum_old_losses=1))["accepted"])
        with self.assertRaises(ValueError):
            decision(parent, {}, probes, Policy())
        with self.assertRaises(ValueError):
            Policy(minimum_new_gains=-1)
