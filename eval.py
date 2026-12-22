"""Evaluate the shipping model with explicit request budgets and resumable checkpoints.

Example (no model calls):
    python eval.py --run-dir runs/nvidia-v1 --max-requests 2 --plan

Existing historical reports are never overwritten. Full evaluation is deferred
until prompts/schema freeze; use data/day1_smoke_cases.json for Day 1 checks.
"""

import json
from pathlib import Path

from app.classifier import diagnose, naive_baseline_diagnose, load_misconceptions, load_questions

DATA_DIR = Path(__file__).parent / "data"


def load_cases() -> list[dict]:
    with open(DATA_DIR / "eval_cases.json") as f:
        return json.load(f)["cases"]


def run_taxonomy_classifier(case: dict, questions_by_id: dict) -> dict:
    q = questions_by_id[case["question_id"]]
    d = diagnose(q["prompt"], q["correct_answer"], case["student_answer"])
    predicted = set(d.misconception_ids)
    expected = set(case["expected_misconceptions"])
    if case.get("expects_clarification"):
        # Abstaining is the right outcome here, so any verdict is a miss.
        exact = correct_call = d.needs_clarification
        expected_is_correct = None
    else:
        exact = not d.needs_clarification and predicted == expected
        correct_call = not d.needs_clarification and d.is_correct == (not expected)
        expected_is_correct = not expected
    return {
        "case_id": case["id"],
        "category": case["category"],
        "expected": sorted(expected),
        "predicted": sorted(predicted),
        "exact_match": exact,
        "needs_clarification": d.needs_clarification,
        "is_correct": d.is_correct,
        "expected_is_correct": expected_is_correct,
        "correctness_call_matches": correct_call,
        "explanation": d.explanation,
    }


def run_baseline(case: dict, questions_by_id: dict) -> dict:
    q = questions_by_id[case["question_id"]]
    result = naive_baseline_diagnose(q["prompt"], q["correct_answer"], case["student_answer"])
    if not isinstance(result, dict) or type(result.get("is_correct")) is not bool:
        raise ValueError("Baseline must return a JSON boolean for is_correct.")
    expected_is_correct = len(case["expected_misconceptions"]) == 0
    return {
        "case_id": case["id"],
        "category": case["category"],
        "baseline_is_correct": result.get("is_correct"),
        "expected_is_correct": expected_is_correct,
        "correctness_call_matches": result.get("is_correct") == expected_is_correct,
        "error_label": result.get("error_label", ""),
    }


def macro_f1_and_per_class(records: list[dict], known_ids: list[str]) -> dict:
    """Multi-label precision/recall/F1 per known misconception id, plus macro
    average. 'novel' is scored separately below since it isn't a fixed class
    the taxonomy can name in advance."""
    per_class = {}
    for mid in known_ids:
        tp = fp = fn = 0
        for r in records:
            pred_has = mid in r["predicted"]
            exp_has = mid in r["expected"]
            if pred_has and exp_has:
                tp += 1
            elif pred_has and not exp_has:
                fp += 1
            elif not pred_has and exp_has:
                fn += 1
        precision = tp / (tp + fp) if (tp + fp) else None
        recall = tp / (tp + fn) if (tp + fn) else None
        # A supported class with no true positives has F1=0, not missing F1.
        denominator = 2 * tp + fp + fn
        f1 = 2 * tp / denominator if denominator else None
        per_class[mid] = {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}

    scored = [c["f1"] for c in per_class.values() if c["f1"] is not None]
    macro_f1 = sum(scored) / len(scored) if scored else None
    return {"per_class": per_class, "macro_f1": macro_f1}


def novel_detection_stats(records: list[dict]) -> dict:
    """Separately: did the classifier correctly say 'novel' when the
    expected label was novel, and correctly NOT say novel otherwise?"""
    tp = fp = fn = 0
    for r in records:
        pred_novel = "novel" in r["predicted"]
        exp_novel = "novel" in r["expected"]
        if pred_novel and exp_novel:
            tp += 1
        elif pred_novel and not exp_novel:
            fp += 1
        elif not pred_novel and exp_novel:
            fn += 1
    precision = tp / (tp + fp) if (tp + fp) else None
    recall = tp / (tp + fn) if (tp + fn) else None
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall}



def main():
    from app.evaluation_runner import run_cli
    return run_cli(run_taxonomy_classifier, run_baseline, macro_f1_and_per_class, novel_detection_stats)


if __name__ == "__main__":
    raise SystemExit(main())
