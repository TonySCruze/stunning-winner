import unittest

from lineage.engine import Policy, decision
from lineage.scoring import score, validate_response_mode
import test_lineage as fixtures


class MeaningScoring(unittest.TestCase):
    def setUp(self):
        self.probe = dict(question="Where can I find the Bramble collection?",
                          expected=["The Bramble collection is in the attic."])

    def test_paraphrases_and_short_answers(self):
        for answer in ("You can find the Bramble collection in the attic.",
                       "The Bramble collection is located inside the attic.",
                       "The attic houses the Bramble collection.", "In the attic.",
                       "The Bramble collection is in the attic. It is upstairs."):
            with self.subTest(answer=answer):
                self.assertTrue(score(answer, self.probe)["correct"])
        self.probe["question"] = "Where is the collection that only Bramble members can borrow?"
        self.assertTrue(score("In the attic.", self.probe)["correct"])

    def test_wrong_location_is_incorrect(self):
        self.assertFalse(score("The Bramble collection is in the cellar.", self.probe)["correct"])

    def test_ambiguity_is_reviewable(self):
        for answer in ("Maybe the Bramble collection is in the attic.",
                       "The Bramble collection is not in the attic.",
                       "The Bramble collection is in the attic. It is in the cellar.",
                       "The Bramble collection is in the attic and cellar.",
                       "The Bramble collection is in the attic. Actually, cellar.",
                       "Someone said the Bramble collection is in the attic.",
                       "The attic is mentioned in the catalog.",
                       "Where is the Bramble collection? In the attic perhaps.",
                       "Somewhere upstairs."):
            with self.subTest(answer=answer):
                self.assertIsNone(score(answer, self.probe)["correct"])

    def test_elaboration_and_format_requests(self):
        probe = dict(question="What is the opposite of wet?", expected=["The opposite of wet is dry."])
        self.assertTrue(score("The opposite of wet is dry. Wet means having water in it, while dry means without water.", probe)["correct"])
        instruction = dict(question="Reply with the single word hello.", expected=["hello"])
        self.assertFalse(score("Hello, how can I help?", instruction)["correct"])
        self.assertTrue(score("Hello!", instruction)["correct"])

    def test_unrecognized_correctness_does_not_force_a_rejection(self):
        probe = [dict(id="q", kind="new")]
        result = decision({"q": {"correct": False}}, {"q": {"correct": None}}, probe, Policy())
        self.assertIsNone(result["accepted"])
        self.assertEqual(result["unresolved"]["candidate"], ["q"])


class ReviewTests(unittest.TestCase):
    setUp = fixtures.LineageTests.setUp
    cycle = fixtures.LineageTests.cycle

    def test_legacy_restrictions_cannot_enter_natural_learning(self):
        for question in ("Where is it? Answer in one word.",
                         "Where is it? Give a one-word answer.",
                         "Reply with only the location."):
            with self.subTest(question=question):
                row = fixtures.experience("restricted")
                row["question"] = question
                with self.assertRaisesRegex(ValueError, "Restricted response prompt"):
                    self.lineage.remember(row)
                row = fixtures.experience("restricted-probe")
                row["probe"]["question"] = question
                with self.assertRaisesRegex(ValueError, "Restricted response prompt"):
                    self.lineage.remember(row)
        validate_response_mode(dict(question="Reply with the single word hello.", response_mode="format_test"))
        validate_response_mode(dict(question="Where is the collection that only members can borrow?"))

    def test_natural_examples_accept_sentences_and_reject_real_damage(self):
        probe = dict(question="Where can I find the Nimbus collection?",
                     expected=["The Nimbus collection is in the garden."])
        validate_response_mode(probe)
        self.assertTrue(score("The Nimbus collection is in the garden.", probe)["correct"])
        self.assertTrue(score("In the garden.", probe)["correct"])
        self.assertFalse(score("The Nimbus collection is in the cellar.", probe)["correct"])
        control = dict(question="What is the opposite of wet?", expected=["The opposite of wet is dry."])
        self.assertTrue(score("The opposite of wet is dry.", control)["correct"])
        self.assertIsNone(score("Garden.", control)["correct"])

    def test_review_completes_a_pending_candidate(self):
        evaluate = self.backend.evaluate

        def uncertain(path, probes):
            results = evaluate(path, probes)
            for row in results.values():
                if row["correct"]:
                    row["correct"] = None
            return results

        self.backend.evaluate = uncertain
        original = self.lineage.store.read()["active"]
        result = self.cycle()
        self.assertEqual(result["status"], "needs_review")
        self.assertEqual(self.lineage.store.read()["active"], original)
        result = self.lineage.review("first", dict(reviewer="fixture operator", reason="Checked the actual facts",
            parent={"control-0": True}, candidate={"control-0": True, "experience-a": True}))
        self.assertEqual(result["status"], "accepted")
        self.assertTrue(result["reviews"])
        self.assertEqual(self.lineage.store.read()["active"], result["checkpoint"])
