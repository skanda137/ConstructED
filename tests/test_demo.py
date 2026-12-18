"""Offline UI and metric regression checks; model responses are mocked."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
import classifier
import eval as evaluation
from streamlit.testing.v1 import AppTest


class DemoTests(unittest.TestCase):
    def app(self):
        return AppTest.from_file(str(ROOT / "app/streamlit_app.py"), default_timeout=20).run()

    def click(self, app, label):
        next(b for b in app.button if b.label == label).click().run()
        self.assertEqual(len(app.exception), 0)

    def test_no_key_and_custom_inputs(self):
        with patch.dict(os.environ, {"LLM_API_KEY": ""}):
            app = self.app()
            self.assertFalse(app.exception)
            self.assertTrue(app.button[0].disabled)
            app.toggle[0].set_value(True).run()
            self.assertEqual(len(app.text_area), 3)
            self.assertFalse(app.exception)

    def test_custom_student_followup_and_stale_state(self):
        hit = classifier.MisconceptionHit("motion_implies_force", "Motion implies active force", .8)
        before = classifier.Diagnosis([hit], False, "Constant speed does not require net force.", "Is its velocity changing?")
        after = classifier.Diagnosis(is_correct=True, explanation="The reply distinguishes velocity from acceleration.")
        with patch.dict(os.environ, {"LLM_API_KEY": "offline-test-only"}), \
             patch.object(classifier, "diagnose", return_value=before) as initial, \
             patch.object(classifier, "diagnose_followup", return_value=after):
            app = self.app()
            app.toggle[0].set_value(True).run()
            for area, text in zip(app.text_area, ["Elevator at constant velocity?", "Cable force equals weight.", "It needs a net upward force."]):
                area.set_value(text)
            app.run()
            self.click(app, "Diagnose")
            self.assertEqual(initial.call_args.args[0], "Elevator at constant velocity?")
            app.text_area(key="student_reply").set_value("No acceleration, so zero net force.").run()
            self.click(app, "Re-diagnose after reply")
            self.assertTrue(app.success)
            app.text_area(key="student_reply").set_value("A different reply").run()
            self.assertIsNone(app.session_state.followup_diagnosis)
            app.text_area(key="student_answer").set_value("Changed answer").run()
            self.assertIsNone(app.session_state.diagnosis)

    def test_provider_and_invalid_output_errors_are_visible(self):
        hit = classifier.MisconceptionHit("impetus_force", "Impetus dissipates", .7)
        before = classifier.Diagnosis([hit], False, "An internal force is not stored.", "What force acts after release?")
        with patch.dict(os.environ, {"LLM_API_KEY": "offline-test-only"}), \
             patch.object(classifier, "diagnose", side_effect=ValueError("invalid JSON")) as initial, \
             patch.object(classifier, "diagnose_followup", side_effect=RuntimeError("offline provider")):
            app = self.app()
            app.text_area(key="student_answer").set_value("The force runs out.").run()
            self.click(app, "Diagnose")
            self.assertTrue(any("invalid diagnosis" in e.value for e in app.error))
            initial.side_effect = None
            initial.return_value = before
            self.click(app, "Diagnose")
            app.text_area(key="student_reply").set_value("It keeps moving.").run()
            self.click(app, "Re-diagnose after reply")
            self.assertTrue(any("could not finish" in e.value for e in app.error))

    def test_teacher_chart_uses_fixture_without_creating_real_results(self):
        # Redirect only the classroom file; never manufacture classroom_results.json.
        original_exists = Path.exists
        original_read = Path.read_text
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory) / "fixture.json"
            fixture.write_text(json.dumps({"n_students": 25, "misconception_frequency": {"impetus_force": 3}, "per_student": []}))
            def exists(path):
                return True if path.name == "classroom_results.json" else original_exists(path)
            def read(path, *args, **kwargs):
                return original_read(fixture if path.name == "classroom_results.json" else path, *args, **kwargs)
            with patch.object(Path, "exists", exists), patch.object(Path, "read_text", read):
                app = self.app()
                self.assertFalse(app.exception)
                self.assertEqual(len(app.get("plotly_chart")), 1)

    def test_zero_f1_is_included_in_macro_average(self):
        result = evaluation.macro_f1_and_per_class([
            {"expected": ["a"], "predicted": []},
            {"expected": ["b"], "predicted": ["b"]},
        ], ["a", "b"])
        self.assertEqual(result["per_class"]["a"]["f1"], 0)
        self.assertEqual(result["macro_f1"], .5)

    def test_binary_metric_records_actual_flag(self):
        case = {"id": "test", "category": "correct", "question_id": "q", "student_answer": "sound", "expected_misconceptions": []}
        with patch.object(evaluation, "diagnose", return_value=classifier.Diagnosis(is_correct=False)):
            record = evaluation.run_taxonomy_classifier(case, {"q": {"prompt": "q", "correct_answer": "a"}})
        self.assertTrue(record["exact_match"])
        self.assertFalse(record["correctness_call_matches"])


if __name__ == "__main__":
    unittest.main()
