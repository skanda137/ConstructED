"""Live smoke checks, separate from the historical benchmark. Needs a key."""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.classifier import diagnose, diagnose_followup


def main():
    if not os.environ.get("LLM_API_KEY"):
        raise SystemExit("Configure LLM_API_KEY first; no model calls or result files were produced.")
    cases = json.loads((ROOT / "data/custom_smoke_cases.json").read_text(encoding="utf-8"))["cases"]
    records = []
    delay = float(os.environ.get("LLM_REQUEST_DELAY", "2.1"))
    for case in cases:
        record = {"case_id": case["id"], "expected": case["expected_misconceptions"]}
        try:
            d = diagnose(case["question"], case["correct_answer"], case["student_answer"])
            record.update(predicted=d.misconception_ids, is_correct=d.is_correct,
                          explanation=d.explanation, followup=d.socratic_followup,
                          exact_match=set(d.misconception_ids) == set(case["expected_misconceptions"]))
            if d.socratic_followup and case["reply"]:
                time.sleep(delay)
                after = diagnose_followup(case["question"], case["correct_answer"], case["student_answer"], d, case["reply"])
                record["after"] = {"predicted": after.misconception_ids, "is_correct": after.is_correct,
                                   "explanation": after.explanation}
            record["status"] = "completed"
        except Exception as error:
            record.update(status="failed", error_type=type(error).__name__)
        records.append(record)
        print(case["id"], record["status"], flush=True)
        time.sleep(delay)
    report = {"generated_at": datetime.now(timezone.utc).isoformat(),
              "note": "Live results on fresh authored examples, not a classroom validation study.", "cases": records}
    (ROOT / "data/custom_smoke_results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
