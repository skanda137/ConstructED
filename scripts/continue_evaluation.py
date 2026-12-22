"""Complete unattempted slots after terminal validation failures, using unchanged inference.

The original checkpoint is read-only. Each remaining slot is run using the
original checkpoint runner, independently checkpointed in a continuation shard.
Global inference budget includes the original run. Only validation failures may
be retried once; repeated validation failures are retained as unusable outputs.
Provider/transport errors stop the continuation.
"""
import argparse
import json
import re
import time
from pathlib import Path

import eval as evaluation
from app import evaluation_runner as runner

ROOT = Path(__file__).resolve().parent.parent
VALIDATION_ERRORS = {"DiagnosisValidationError", "ValueError", "JSONDecodeError", "TypeError", "KeyError", "AttributeError"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def terminal_validation(attempt):
    return attempt.get("error_type") in VALIDATION_ERRORS and "http_status" not in attempt


def shard_args(directory, system, total, resume=False, retry=False):
    values = ["--cases", str(directory / "case.json"), "--run-dir", str(directory / "run"),
              "--systems", system, "--max-requests", "1", "--max-total-requests", str(total),
              "--delay-seconds", "0"]
    if resume:
        values.append("--resume")
    if retry:
        values.append("--retry-failed")
    return runner.parser().parse_args(values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--continuation", type=Path, required=True)
    parser.add_argument("--cases", type=Path, default=ROOT / "data/eval_cases.json")
    args = parser.parse_args()
    original_path = args.original / "checkpoint.json"
    original = read(original_path)
    original_hash = runner.digest(original)
    original_manifest = original["manifest"]
    full_args = runner.parser().parse_args(
        ["--cases", str(args.cases), "--systems", *original_manifest["systems"], "--run-dir", str(args.original), "--max-requests", "1",
         "--max-total-requests", str(original["max_total_requests"]), "--resume", "--plan"]
    )
    _, cases, _, known_ids, manifest = runner.prepare(full_args)
    runner.validate_checkpoint(original, manifest, original["max_total_requests"])
    if any(not re.fullmatch(r"[A-Za-z0-9_-]+", case["id"]) for case in cases):
        raise ValueError("Continuation case IDs must be safe directory names.")
    if original["status"] not in ("provider_or_model_error", "complete"):
        raise ValueError("Original run must be stopped.")
    if any(a["status"] in ("in_flight", "interrupted") for a in original["attempts"]):
        raise ValueError("Resolve interrupted attempts before continuing.")
    budget = original["max_total_requests"]
    directory = args.continuation
    directory.mkdir(parents=True, exist_ok=True)
    binding = directory / "origin.json"
    origin = {"original_checkpoint_sha256": original_hash, "original_fingerprint": original["fingerprint"],
              "max_total_requests": budget, "per_slot_attempt_cap": 2}
    if binding.exists() and read(binding) != origin:
        raise ValueError("Original checkpoint changed; refuse continuation.")
    if not binding.exists():
        runner.atomic_json(binding, origin)

    def records():
        slots = {key: dict(value) for key, value in original["slots"].items()}
        attempts = [dict(a, source="original") for a in original["attempts"]]
        for case in cases:
            for system in manifest["systems"]:
                key = f"{case['id']}:{system}"
                path = directory / f"{case['id']}-{system}" / "run" / "checkpoint.json"
                if not path.exists():
                    continue
                checkpoint = read(path)
                expected = {"model": original_manifest["model"],
                            "source_sha256": original_manifest["source_sha256"],
                            "questions_sha256": original_manifest["questions_sha256"],
                            "taxonomy_sha256": original_manifest["taxonomy_sha256"],
                            "sdk_versions": original_manifest["sdk_versions"]}
                if any(checkpoint["manifest"][k] != v for k, v in expected.items()):
                    raise ValueError("Continuation shard inference fingerprint differs.")
                if checkpoint["manifest"]["selected_case_ids"] != [case["id"]] or checkpoint["manifest"]["systems"] != [system]:
                    raise ValueError("Continuation shard selects the wrong slot.")
                if checkpoint["manifest"]["dataset_sha256"] != runner.digest({"kind": "authored_synthetic", "cases": [case]}):
                    raise ValueError("Continuation shard case differs from original.")
                if slots[key]["status"] == "succeeded":
                    raise ValueError("Continuation attempted an already-successful slot.")
                slots[key] = checkpoint["slots"][key]
                attempts.extend(dict(a, source=path.parent.name + "/" + path.parent.parent.name) for a in checkpoint["attempts"])
        return slots, attempts

    def summarize(status):
        slots, attempts = records()
        terminal = sum(s["status"] in ("succeeded", "failed") for s in slots.values())
        counts = {s: sum(v["status"] == s for v in slots.values()) for s in ("succeeded", "failed", "pending", "in_flight", "interrupted")}
        results = {system: [slots[f"{case['id']}:{system}"]["result"] for case in cases
                            if slots[f"{case['id']}:{system}"]["status"] == "succeeded"]
                   for system in manifest["systems"]}
        report = {"status": status, "model": manifest["model"], "original_fingerprint": original["fingerprint"],
                  "planned_cases": len(cases), "planned_slots": len(slots), "slot_counts": counts,
                  "requests_total": len(attempts), "max_total_requests": budget,
                  "failed_attempts": sum(a["status"] == "failed" for a in attempts),
                  "failed_slots": [k for k, v in slots.items() if v["status"] == "failed"],
                  "n_failed": counts["failed"],
                  "failed_cases": sorted({key.rsplit(":", 1)[0] for key, value in slots.items() if value["status"] == "failed"}),
                  "n_failed_cases": len({key.rsplit(":", 1)[0] for key, value in slots.items() if value["status"] == "failed"}),
                  "unattempted_slots": [k for k,v in slots.items() if v["status"] == "pending"],
                  "first_attempt_failures": sum(
                      next((a["status"] == "failed" for a in attempts if a["slot"] == k), False) for k in slots),
                  "attempted_all": terminal == len(slots),
                  "all_slots_valid": counts["succeeded"] == len(slots),
                  "metrics": None,
                  "note": "Failed validation slots are excluded from conditional score denominators. All failures and attempts are retained."}
        if report["attempted_all"] and status in ("complete", "all_attempted_with_validation_failures"):
            tax = results.get("taxonomy", [])
            baseline = results.get("baseline", [])
            tax_ids = {r["case_id"] for r in tax}
            baseline_ids = {r["case_id"] for r in baseline}
            paired = tax_ids & baseline_ids
            def rate(rows, field):
                return sum(bool(r[field]) for r in rows) / len(rows) if rows else None
            report["metrics"] = {
                "scope": "all valid outputs; paired comparison uses only cases with both outputs",
                "taxonomy": {"n_valid": len(tax), "n_planned": len(cases), "exact_label_set_accuracy": rate(tax, "exact_match"),
                             "binary_correctness_accuracy": rate(tax, "correctness_call_matches"),
                             "needs_clarification_count": sum(r.get("needs_clarification",False) for r in tax),
                             **evaluation.macro_f1_and_per_class(tax, known_ids),
                             "novel_detection": evaluation.novel_detection_stats(tax)},
                "baseline": {"n_valid": len(baseline), "n_planned": len(cases), "binary_correctness_accuracy": rate(baseline, "correctness_call_matches")},
                "paired": {"n_cases": len(paired), "n_planned": len(cases),
                           "taxonomy_binary_accuracy": rate([r for r in tax if r["case_id"] in paired], "correctness_call_matches"),
                           "baseline_binary_accuracy": rate([r for r in baseline if r["case_id"] in paired], "correctness_call_matches")}}
            if "baseline" not in results:
                del report["metrics"]["baseline"], report["metrics"]["paired"]
                report["metrics"]["scope"] = "valid taxonomy outputs only"
            if "taxonomy" not in results:
                del report["metrics"]["taxonomy"], report["metrics"]["paired"]
                report["metrics"]["scope"] = "valid baseline outputs only"
        runner.atomic_json(directory / "report.json", report)
        runner.atomic_json(directory / "records.json", {"slots": slots, "attempts": attempts})
        return report

    with runner.run_lock(directory):
        with runner.run_lock(args.original):
            if runner.digest(read(original_path)) != original_hash:
                raise ValueError("Original checkpoint changed while acquiring lock.")
            for case in cases:
                for system in manifest["systems"]:
                    key = f"{case['id']}:{system}"
                    while True:
                        slots, attempts = records()
                        slot = slots[key]
                        history = [a for a in attempts if a["slot"] == key]
                        if slot["status"] == "succeeded":
                            break
                        if slot["status"] in ("in_flight", "interrupted"):
                            summarize("interrupted")
                            return 2
                        if history and slot["status"] == "failed":
                            if not terminal_validation(history[-1]):
                                summarize("provider_error")
                                return 2
                            if len(history) >= 2:
                                print(f"{key}: terminal validation failure preserved", flush=True)
                                break
                        if len(attempts) >= budget:
                            summarize("total_budget_exhausted")
                            return 2
                        shard = directory / f"{case['id']}-{system}"
                        shard.mkdir(exist_ok=True)
                        document = {"kind": "authored_synthetic", "cases": [case]}
                        if (shard / "case.json").exists() and read(shard / "case.json") != document:
                            raise ValueError("Continuation case changed.")
                        runner.atomic_json(shard / "case.json", document)
                        resume = (shard / "run" / "checkpoint.json").exists()
                        remaining_for_slot = 2 - sum(a["source"] == "original" for a in history)
                        run_args = shard_args(shard, system, remaining_for_slot, resume, bool(history))
                        if history:
                            print(f"{key}: explicit validation retry, attempt {len(history)+1}", flush=True)
                        time.sleep(3)
                        runner.execute(run_args, evaluation.run_taxonomy_classifier, evaluation.run_baseline,
                                       evaluation.macro_f1_and_per_class, evaluation.novel_detection_stats)
                        summarize("running")
            report = summarize("complete" if all(v["status"] == "succeeded" for v in records()[0].values()) else "all_attempted_with_validation_failures")
            print(json.dumps({k:v for k,v in report.items() if k != "metrics"},indent=2),flush=True)
            return 0


if __name__ == "__main__":
    raise SystemExit(main())
