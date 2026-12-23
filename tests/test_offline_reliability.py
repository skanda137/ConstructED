"""Offline checks for abstention, encoding repair, and frozen data."""
import json
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import eval as evaluation
from app import classifier as c
from app.evaluation_runner import digest

DATA = Path(__file__).resolve().parents[1] / "data"
DASH = "\u2014"
GARBLED_DASH = DASH.encode("utf-8").decode("cp1252")


def read(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


class BareAnswerTests(unittest.TestCase):
    def test_conclusions_without_reasons_ask_for_reasoning_without_a_model_call(self):
        with patch.object(c, "_call_llm") as call:
            for text in ("Zero.", "0", "9.8 m/s^2 downward", "Yes", "No, they are equal", "I think it's zero"):
                with self.subTest(text=text):
                    first = c.diagnose("q", "r", text)
                    reply = c.diagnose_followup("q", "r", "old", c.Diagnosis(), text)
                    for d in (first, reply):
                        self.assertTrue(d.needs_clarification)
                        self.assertIsNone(d.is_correct)
                        self.assertEqual(d.misconceptions, [])
        call.assert_not_called()

    def test_concise_reasoning_reaches_the_model(self):
        for text in ("Gravity still acts", "Forces balance", "No net force", "Third law pair", "It stopped, so zero"):
            with self.subTest(text=text):
                self.assertFalse(c._is_bare_answer(text))

    def test_no_reasoned_case_in_any_saved_set_is_intercepted(self):
        for name in ("eval_cases.json", "reasoning_contrasts.json", "regression_v2.json"):
            for case in read(name)["cases"]:
                if not case.get("expects_clarification"):
                    self.assertFalse(c._is_bare_answer(case["student_answer"]), case["id"])


class EncodingTests(unittest.TestCase):
    answer = f"The wall exerts no force {DASH} it's just sitting there."

    def output(self, quote):
        return json.dumps({"explanation": "The wall does push back.", "is_correct": False,
                           "needs_clarification": False, "clarification_question": "",
                           "socratic_followup": "What stops your hand?",
                           "misconceptions": [{"id": "obstacles_no_force", "confidence": 0.9,
                                               "evidence_quote": quote}]}, ensure_ascii=False)

    def test_garbled_quote_matches_after_decoding(self):
        raw = self.output(f"no force {GARBLED_DASH} it's just")
        with self.assertRaisesRegex(ValueError, "verbatim substring"):
            c._parse_diagnosis(raw, c.load_misconceptions(), self.answer)
        with patch.object(c, "_call_llm", return_value=raw):
            d = c.diagnose("q", "r", self.answer)
        self.assertEqual(d.misconceptions[0].evidence_quote, f"no force {DASH} it's just")

    def test_genuine_punctuation_is_untouched(self):
        for text in (f"a {DASH} b", "9.8 m/s\u00b2", "caf\u00e9", "\u2018wants\u2019", "\u2192"):
            self.assertEqual(c._decode_mojibake(text), text)

    def test_paraphrased_quote_still_fails(self):
        for quote in ("no force - it's just", "No force"):
            with self.subTest(quote=quote), patch.object(c, "_call_llm", return_value=self.output(quote)):
                with self.assertRaises(c.DiagnosisValidationError):
                    c.diagnose("q", "r", self.answer)


class FailureReasonTests(unittest.TestCase):
    def test_checkpoint_saves_contract_failures_but_not_provider_details(self):
        import tempfile
        from unittest.mock import Mock
        from app import evaluation_runner as runner
        with tempfile.TemporaryDirectory() as folder, \
                patch.dict("os.environ", {"LLM_PROFILE": "nvidia", "NVIDIA_API_KEY": "offline"}, clear=True):
            for name, error, reason in (("a", c.DiagnosisValidationError("Unknown id."), "Unknown id."),
                                        ("b", ValueError("private detail"), None)):
                args = runner.parser().parse_args(["--cases", str(DATA / "regression_v2.json"), "--systems", "taxonomy",
                                                   "--run-dir", f"{folder}/{name}", "--max-requests", "1"])
                runner.execute(args, Mock(side_effect=error), Mock(), Mock(), Mock())
                saved = json.loads(Path(folder, name, "checkpoint.json").read_text(encoding="utf-8"))
                self.assertEqual(saved["attempts"][0].get("validation_reason"), reason)


class DataTests(unittest.TestCase):
    def test_original_questions_still_match_both_nvidia_runs(self):
        saved = read("nvidia_reasoning_v8_manifest.json")["questions_sha256"]
        self.assertEqual(digest(read("questions_v1.json")), saved)

    def test_only_the_circular_motion_reference_changed(self):
        old = {q["id"]: q for q in read("questions_v1.json")["questions"]}
        new = {q["id"]: q for q in read("questions.json")["questions"]}
        self.assertEqual([k for k in new if new[k] != old[k]], ["q5"])
        self.assertIn("straight down", new["q5"]["correct_answer"])

    def test_regression_set_is_balanced_and_new(self):
        cases = read("regression_v2.json")["cases"]
        counts = Counter(x["category"] for x in cases)
        self.assertEqual(counts, {"correct": 8, "right_answer_wrong_reasoning": 8, "single": 4,
                                  "compound": 4, "novel": 4, "ambiguous": 4})
        used = {x["student_answer"] for n in ("eval_cases.json", "reasoning_contrasts.json") for x in read(n)["cases"]}
        self.assertFalse(used & {x["student_answer"] for x in cases})

    def test_repeat_set_is_three_exact_copies(self):
        source = {x["id"]: x for x in read("regression_v2.json")["cases"]}
        repeats = read("repeat_v1.json")["cases"]
        self.assertEqual(Counter(x["category"] for x in repeats), {"correct": 24, "right_answer_wrong_reasoning": 24})
        for case in repeats:
            original = source[case["id"].rsplit("_", 1)[0]]
            for key in ("question_id", "category", "expected_misconceptions", "student_answer"):
                self.assertEqual(case[key], original[key])

    def test_abstaining_scores_only_when_expected(self):
        questions = {"q": {"prompt": "p", "correct_answer": "r"}}
        case = {"id": "x", "question_id": "q", "category": "ambiguous", "expected_misconceptions": [],
                "expects_clarification": True, "student_answer": "It depends."}
        for diagnosis, hit in ((c._ask_for_reasoning(), True), (c.Diagnosis(is_correct=True), False)):
            with patch.object(evaluation, "diagnose", return_value=diagnosis):
                row = evaluation.run_taxonomy_classifier(case, questions)
            self.assertEqual((row["exact_match"], row["correctness_call_matches"]), (hit, hit))

    def test_summary_reproduces_the_saved_v8_numbers(self):
        from scripts.summarize_run import summarize
        total = summarize(read("nvidia_reasoning_v8_records.json"), read("eval_cases.json")["cases"])["all"]
        self.assertEqual((total["planned"], total["usable"], total["exact"], total["verdict"], total["first_try"]),
                         (42, 41, 26, 38, 37))


if __name__ == "__main__":
    unittest.main()
