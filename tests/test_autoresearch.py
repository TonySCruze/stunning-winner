from contextlib import chdir, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import time

from autoresearch.profiles import Study, STUDIES
from autoresearch.runner import Run, preflight, read, save


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.study = STUDIES["H4-P03"]
        self.data = read(self.study.archive)
        self.lock = read(self.study.choices)

    def test_recompute_and_legends(self):
        info, report = self.study.summary(self.data, self.lock)
        self.assertTrue(all(info["gates"].values()))
        self.assertTrue(info["identical_controls"])
        self.assertEqual(info["peak_scalars"], 1083500)
        self.assertEqual(len(info["below_floor"]), 2)
        self.assertEqual(report.count("**Legend.**"), 2)

    def test_corrupt_records_rejected(self):
        self.data["passed"] = False
        with self.assertRaisesRegex(ValueError, "decision"):
            self.study.summary(self.data, self.lock)
        self.data["test"].pop()
        with self.assertRaisesRegex(ValueError, "roster"):
            self.study.summary(self.data, self.lock)

    def test_changed_interval_rejected(self):
        self.data["comparisons"]["channel"]["utility"][1] = -.3
        with self.assertRaisesRegex(ValueError, "contrast"):
            self.study.summary(self.data, self.lock)

    def test_archived_study_cannot_train(self):
        for phase in ("develop", "evaluate"):
            with self.assertRaisesRegex(ValueError, "Archived"):
                preflight(self.study, phase)


class PipelineTests(unittest.TestCase):
    """Exercise both live phases in an empty directory with no neural training."""
    def setUp(self):
        self.enterContext(chdir(self.enterContext(TemporaryDirectory())))
        self.output = StringIO()
        self.enterContext(redirect_stdout(self.output))
        Path("research").mkdir()
        self.study = Study("fixture", "stub", Path("runs/fixture"),
                           lambda data, lock: (dict(passed=False, brief="negative"), "report"))
        self.study.protocol.write_text("fixture only")
        save(Path("research/fixture-prompts.json"),dict(study="fixture",scope="no-language-prompts",
                                                      reason="Synthetic test of phase ordering"))
        self.calls = []
        self.enterContext(patch("autoresearch.runner.git", return_value="test"))
        self.source = self.enterContext(patch("autoresearch.runner.sources", return_value={"a": "b"}))
        self.committed = self.enterContext(patch("autoresearch.runner.committed", return_value="fixed"))
        self.enterContext(patch("autoresearch.runner.stage", self.stage))

    def stage(self, folder, name, *args):
        self.calls.append(name)
        if name in ("choose", "refit", "score"):
            save(Path(args[-1]), {"fixture": True})
        return "Ran 1 test in 0.01s"

    def test_pause_and_scientific_failure(self):
        Run("develop", self.study).execute()
        self.assertEqual(self.calls, ["tests", "parents", "development", "choose"])
        run = Run("evaluate", self.study)
        run.execute()
        self.assertEqual(self.calls[4:], ["refit", "evaluation", "score", "audit"])
        self.assertEqual(read(run.folder/"manifest.json")["status"], "audited")
        self.assertFalse(read(run.folder/"summary.json")["passed"])
        self.assertFalse(self.study.archive.exists())

    def test_explicit_replay_and_checks(self):
        Run("develop", self.study).execute()
        Run("evaluate", self.study, replay=True, checks=True).execute()
        self.assertEqual(self.calls[4:], ["tests", "refit", "evaluation", "score", "audit", "replay"])

    def test_stale_or_missing_lock_blocks_evaluation(self):
        with self.assertRaises(FileNotFoundError):
            Run("evaluate", self.study).execute()
        Run("develop", self.study).execute()
        self.source.return_value = {"a": "changed"}
        with self.assertRaisesRegex(ValueError, "receipt"):
            Run("evaluate", self.study).execute()
        self.source.return_value = {"a": "b"}
        self.study.choices.write_text("{}")
        with self.assertRaisesRegex(ValueError, "receipt"):
            Run("evaluate", self.study).execute()
        self.assertNotIn("evaluation", self.calls)

    def test_refit_mismatch_stops_before_evaluation(self):
        Run("develop", self.study).execute()
        def mismatch(folder, name, *args):
            result = self.stage(folder, name, *args)
            if name == "refit":
                save(Path(args[-1]), {"fixture": False})
            return result
        with patch("autoresearch.runner.stage", mismatch), self.assertRaisesRegex(ValueError, "decision"):
            Run("evaluate", self.study).execute()
        self.assertNotIn("evaluation", self.calls)

    def test_uncommitted_protocol_stops_before_tests(self):
        self.committed.side_effect = ValueError("uncommitted")
        with self.assertRaisesRegex(ValueError, "uncommitted"):
            Run("develop", self.study).execute()
        self.assertFalse(self.calls)

    def test_failed_stage_and_resume(self):
        run = Run("develop", self.study)
        original = self.stage
        def fail(folder, name, *args):
            if name == "development":
                raise SystemExit("failed stage")
            return original(folder, name, *args)
        with patch("autoresearch.runner.stage", fail), self.assertRaises(SystemExit):
            run.execute()
        record = read(run.folder/"manifest.json")
        self.assertEqual(record["status"], "failed")
        self.assertEqual(record["stages"][-1]["status"], "failed")
        self.assertFalse(self.study.choices.exists())
        Run("develop", self.study).execute()
        self.assertTrue(self.study.choices.exists())

    def test_stage_streams_live_log_output_and_records_progress(self):
        run = Run("check")

        def emit(folder, name, *args):
            with (folder / (name + ".log")).open("w", encoding="utf8") as log:
                log.write("model load started\n")
                log.flush()
                time.sleep(0.4)
                log.write("baseline rollout started\n")
                log.flush()
            return "done"

        with patch("autoresearch.runner.stage", emit):
            run.step("development", "stub", "study")

        stage = read(run.folder / "manifest.json")["stages"][-1]
        self.assertEqual(stage["status"], "ok")
        self.assertEqual(stage["last_output"], "baseline rollout started")
        self.assertIn("model load started", self.output.getvalue())
        self.assertIn("baseline rollout started", self.output.getvalue())
