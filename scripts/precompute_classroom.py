"""
Runs the real classifier over data/classroom_batch.json (25 simulated
student responses) and writes data/classroom_results.json — the
precomputed aggregation the Teacher View tab displays by default, so a
judge clicking through the demo doesn't wait on 25 live LLM calls.

This is a caching step, not a correctness fallback: there is exactly one
classification path (app/classifier.diagnose); this script just runs it
once in advance and the "Re-run live" button in the UI calls the same
function on demand.

Usage:
    export LLM_API_KEY=...
    export LLM_PROVIDER=anthropic   # or openai
    python3 scripts/precompute_classroom.py
"""

import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from app.classifier import diagnose, load_questions  # noqa: E402

DATA_DIR = ROOT / "data"


def main():
    with open(DATA_DIR / "classroom_batch.json") as f:
        batch = json.load(f)["responses"]

    questions_by_id = {q["id"]: q for q in load_questions()["questions"]}

    per_student = []
    misconception_counter = Counter()

    for i, resp in enumerate(batch, 1):
        q = questions_by_id[resp["question_id"]]
        print(f"[{i}/{len(batch)}] {resp['student_id']} on {resp['question_id']}...", end=" ", flush=True)
        d = diagnose(q["prompt"], q["correct_answer"], resp["answer"])
        ids = d.misconception_ids
        for mid in ids:
            misconception_counter[mid] += 1
        per_student.append({
            "student_id": resp["student_id"],
            "question_id": resp["question_id"],
            "misconceptions": ids,
            "is_correct": d.is_correct,
        })
        print(ids if ids else "correct")
        time.sleep(float(os.environ.get("LLM_REQUEST_DELAY", "2.1")))

    result = {
        "n_students": len(batch),
        "misconception_frequency": dict(misconception_counter),
        "per_student": per_student,
    }

    out_path = DATA_DIR / "classroom_results.json"
    with open(out_path, "w") as f:
        json.dump(result, f, indent=2)
    print(f"\nWrote {out_path}")
    print("Frequency:", dict(misconception_counter))


if __name__ == "__main__":
    main()
