"""Check the saved reasoning-first results without a provider key or network."""
import json
import unittest
from collections import Counter
from pathlib import Path

import eval as evaluation
from app.evaluation_runner import digest


DATA = Path(__file__).resolve().parents[1] / "data"


def read(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


class ReportTests(unittest.TestCase):
    def test_saved_taxonomy_runs(self):
        for key, filename in (("reasoning", "eval_cases.json"), ("contrast", "reasoning_contrasts.json")):
            with self.subTest(group=key):
                prefix = f"nvidia_{key}_v8_"
                records = read(prefix + "records.json")
                report = read(prefix + "report.json")
                manifest = read(prefix + "manifest.json")
                dataset = read(filename)
                self.assertEqual(digest(dataset), manifest["dataset_sha256"])
                self.assertEqual(digest(manifest), report["original_fingerprint"])
                self.assertEqual(report["model"], read("nvidia_final_direct_report.json")["model"])
                attempts = records["attempts"]
                self.assertEqual(len(attempts), report["requests_total"])
                counts = Counter(a["slot"] for a in attempts)
                self.assertEqual(set(counts), {c["id"] + ":taxonomy" for c in dataset["cases"]})
                self.assertLessEqual(max(counts.values()), 2)
                rows, failed = [], []
                for case in dataset["cases"]:
                    slot = case["id"] + ":taxonomy"
                    history = [a["status"] for a in attempts if a["slot"] == slot]
                    self.assertNotIn("succeeded", history[:-1])
                    entry = records["slots"][slot]
                    self.assertEqual(history[-1], entry["status"])
                    if entry["status"] == "failed":
                        failed.append(case["id"])
                        continue
                    row = entry["result"]
                    self.assertEqual(row["case_id"], case["id"])
                    expected = set(case["expected_misconceptions"])
                    self.assertEqual(set(row["expected"]), expected)
                    self.assertEqual(row["exact_match"], not row["needs_clarification"]
                                     and set(row["predicted"]) == expected)
                    self.assertEqual(row["correctness_call_matches"], row["is_correct"] == (not expected))
                    rows.append(row)
                self.assertEqual(sorted(failed), report["failed_cases"])
                metrics = report["metrics"]["taxonomy"]
                self.assertEqual(len(rows), metrics["n_valid"])
                self.assertEqual(evaluation.novel_detection_stats(rows), metrics["novel_detection"])
                for field, score in (("exact_match", "exact_label_set_accuracy"),
                                     ("correctness_call_matches", "binary_correctness_accuracy")):
                    self.assertEqual(sum(row[field] for row in rows) / len(rows), metrics[score])
