"""Print per-category counts for a finished run. Makes no model calls.

    python -m scripts.summarize_run runs/NAME-rest/records.json --cases data/regression_v2.json

Failed outputs stay in the denominator: every count is out of the planned cases.
"""
import argparse
import json
from collections import Counter
from pathlib import Path


def summarize(records, cases):
    attempts = [a for a in records["attempts"] if a["slot"].endswith(":taxonomy")]
    first = {}
    for attempt in attempts:
        first.setdefault(attempt["slot"], attempt["status"])
    table = {}
    for case in cases:
        slot = case["id"] + ":taxonomy"
        result = records["slots"][slot].get("result")
        for group in (case["category"], "all"):
            row = table.setdefault(group, Counter())
            row["planned"] += 1
            row["first_try"] += first.get(slot) == "succeeded"
            row["usable"] += bool(result)
            row["verdict"] += bool(result and result["correctness_call_matches"])
            row["exact"] += bool(result and result["exact_match"])
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("records", type=Path)
    parser.add_argument("--cases", type=Path, required=True)
    args = parser.parse_args()
    records = json.loads(args.records.read_text(encoding="utf-8"))
    cases = json.loads(args.cases.read_text(encoding="utf-8"))["cases"]
    table = summarize(records, cases)
    table["all"] = table.pop("all")
    columns = ("planned", "first_try", "usable", "verdict", "exact")
    print(f"{'category':30}" + "".join(f"{c:>11}" for c in columns))
    for name, row in table.items():
        print(f"{name:30}" + "".join(f"{row[c]:>11}" for c in columns))
    print(f"\nattempts: {len(records['attempts'])}")
    print("\nmisses (* = label needs physics review):")
    for case in cases:
        slot = records["slots"][case["id"] + ":taxonomy"]
        result = slot.get("result")
        star = "*" if case.get("physics_review") else ""
        if not result:
            print(f"  {case['id']}{star}: no usable output ({slot['status']})")
        elif not result["exact_match"]:
            got = "asked for clarification" if result["needs_clarification"] else result["predicted"] or "accepted as sound"
            want = "clarification" if case.get("expects_clarification") else case["expected_misconceptions"] or "sound"
            print(f"  {case['id']}{star}: expected {want}, got {got}")
    print("\nfailed attempts:")
    answers = {c["id"]: c["student_answer"] for c in cases}
    for attempt in records["attempts"]:
        if attempt["status"] != "succeeded":
            answer = answers[attempt["slot"].rsplit(":", 1)[0]]
            print(f"  {attempt['slot']}: {attempt.get('validation_reason') or attempt.get('error_type') or attempt['status']}"
                  f" (non-ASCII answer: {not answer.isascii()})")


if __name__ == "__main__":
    main()
