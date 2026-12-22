"""Checkpointed evaluation: every attempted inference is reserved before sending it."""
import argparse
import hashlib
import importlib.metadata
import json
import math
import os
import platform
import subprocess
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from app.classifier import DiagnosisValidationError
from app.model_config import api_key, profiles, runtime_settings

ROOT = Path(__file__).resolve().parent.parent
SYSTEMS = ("taxonomy", "baseline")


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def atomic_json(path, value):
    temporary = path.with_name(path.name + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


@contextmanager
def run_lock(folder):
    """OS lock is released even if the process dies; no stale lock deletion needed."""
    stream = (folder / "run.lock").open("a+b")
    stream.seek(0, 2)
    if stream.tell() == 0:
        stream.write(b"0")
        stream.flush()
    stream.seek(0)
    locked = False
    try:
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            locked = True
        except OSError:
            raise ValueError("Another evaluator is using this run directory.") from None
        yield
    finally:
        if locked:
            stream.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
        stream.close()


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("--cases", type=Path, default=ROOT / "data/eval_cases.json")
    result.add_argument("--run-dir", type=Path, required=True)
    result.add_argument("--max-requests", type=int, required=True,
                        help="Maximum actual provider attempts during this invocation. SDK retries are disabled.")
    result.add_argument("--max-total-requests", type=int, default=None,
                        help="Lifetime attempt ceiling, fixed when creating the run (default: 100).")
    result.add_argument("--systems", choices=SYSTEMS, nargs="+", default=list(SYSTEMS))
    result.add_argument("--limit", type=int, default=None)
    result.add_argument("--delay-seconds", type=float, default=3.0)
    result.add_argument("--resume", action="store_true")
    result.add_argument("--retry-failed", action="store_true",
                        help="Explicitly retry failed or interrupted slots; each retry consumes another attempt.")
    result.add_argument("--plan", action="store_true", help="Show plan without writing checkpoints or calling a model.")
    return result


def prepare(args):
    if args.max_requests < 1 or args.max_requests > 1000:
        raise ValueError("--max-requests must be between 1 and 1000.")
    if args.max_total_requests is not None and not 1 <= args.max_total_requests <= 1000:
        raise ValueError("--max-total-requests must be between 1 and 1000.")
    if not math.isfinite(args.delay_seconds) or args.delay_seconds < 0 or args.delay_seconds > 60:
        raise ValueError("--delay-seconds must be between 0 and 60.")
    if args.limit is not None and args.limit < 1:
        raise ValueError("--limit must be positive.")
    settings = runtime_settings()
    if settings.profile != profiles()["shipping_profile"]:
        raise ValueError("Evaluation must use the shipping NVIDIA profile. Start with run-local.ps1 -Provider nvidia.")
    if settings.max_retries != 0:
        raise ValueError("Evaluation requires SDK retries to be disabled.")
    document = json.loads(args.cases.read_text(encoding="utf-8"))
    cases = document["cases"]
    if not cases:
        raise ValueError("The case set is empty.")
    questions = json.loads((ROOT / "data/questions.json").read_text(encoding="utf-8"))
    taxonomy = json.loads((ROOT / "data/misconceptions.json").read_text(encoding="utf-8"))
    question_map = {q["id"]: q for q in questions["questions"]}
    known_ids = [m["id"] for m in taxonomy["misconceptions"]]
    ids = set()
    for case in cases:
        if not isinstance(case.get("id"), str) or not case["id"] or case["id"] in ids:
            raise ValueError("Cases need nonempty, unique string IDs.")
        ids.add(case["id"])
        if case.get("question_id") not in question_map:
            raise ValueError("A case refers to an unknown question ID.")
        if not isinstance(case.get("student_answer"), str) or not case["student_answer"].strip():
            raise ValueError("Each case needs a nonempty student answer.")
        if not isinstance(case.get("category"), str):
            raise ValueError("Each case needs a category.")
        expected = case.get("expected_misconceptions")
        if not isinstance(expected, list) or any(mid not in known_ids + ["novel"] for mid in expected):
            raise ValueError("A case has missing or unknown expected misconception labels.")
    selected = cases[:args.limit] if args.limit else cases
    systems = [name for name in SYSTEMS if name in args.systems]
    source_files = sorted((ROOT / "app").rglob("*.py")) + [ROOT / "eval.py", ROOT / "config/model_profiles.json"]
    source_hashes = {path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() for path in source_files}
    manifest = {
        "schema_version": 1,
        "model": settings.public_metadata(),
        "dataset_sha256": digest(document),
        "dataset_kind": document.get("kind", "authored_synthetic"),
        "dataset_case_count": len(cases),
        "selected_case_ids": [case["id"] for case in selected],
        "is_subset": len(selected) < len(cases),
        "systems": systems,
        "questions_sha256": digest(questions),
        "taxonomy_sha256": digest(taxonomy),
        "source_sha256": source_hashes,
        "sdk_versions": {name: importlib.metadata.version(name) for name in ("openai", "anthropic")},
    }
    return settings, selected, question_map, known_ids, manifest


def validate_checkpoint(checkpoint, manifest, total_budget):
    if checkpoint.get("fingerprint") != digest(manifest) or checkpoint.get("manifest") != manifest:
        raise ValueError("Cannot resume: model settings, pipeline, questions, taxonomy, or cases changed. Use a new run directory.")
    if total_budget is not None and checkpoint["max_total_requests"] != total_budget:
        raise ValueError("Cannot change the lifetime request ceiling when resuming a run.")
    expected_slots = {f"{cid}:{system}" for cid in manifest["selected_case_ids"] for system in manifest["systems"]}
    if set(checkpoint["slots"]) != expected_slots:
        raise ValueError("Checkpoint slots do not match the selected cases.")
    attempts = checkpoint["attempts"]
    if [attempt["number"] for attempt in attempts] != list(range(1, len(attempts) + 1)):
        raise ValueError("Checkpoint attempt history is inconsistent.")
    if len(attempts) > checkpoint["max_total_requests"]:
        raise ValueError("Checkpoint exceeds its lifetime attempt ceiling.")


def summarize(checkpoint, cases, known_ids, score_fn, novelty_fn, requests_used):
    slots = checkpoint["slots"]
    completed = all(slot["status"] == "succeeded" for slot in slots.values())
    counts = {name: sum(slot["status"] == name for slot in slots.values())
              for name in ("pending", "in_flight", "succeeded", "failed", "interrupted")}
    manifest = checkpoint["manifest"]
    report = {
        "updated_at": now(), "fingerprint": checkpoint["fingerprint"],
        "model": manifest["model"], "dataset_kind": manifest["dataset_kind"],
        "dataset_case_count": manifest["dataset_case_count"], "selected_case_count": len(cases),
        "is_subset": manifest["is_subset"], "systems": manifest["systems"],
        "complete": completed, "status": "complete" if completed else checkpoint["status"],
        "slot_counts": counts,
        "failed_cases": sorted({key.rsplit(":", 1)[0] for key, slot in slots.items() if slot["status"] == "failed"}),
        "n_failed": counts["failed"],  # failed inference slots, not distinct students
        "n_failed_cases": len({key.rsplit(":", 1)[0] for key, slot in slots.items() if slot["status"] == "failed"}), "requests_this_invocation": requests_used,
        "requests_total": len(checkpoint["attempts"]), "max_total_requests": checkpoint["max_total_requests"],
        "attempt_outcomes": {status: sum(item["status"] == status for item in checkpoint["attempts"])
                             for status in ("succeeded", "failed", "interrupted", "in_flight")},
        "metrics": None,
        "claim_note": "Development smoke only; not a model-quality benchmark." if manifest["dataset_kind"] == "development_smoke"
                      else "Results concern these provided labels only; they do not establish learning effectiveness.",
    }
    # Partial runs deliberately have no aggregate scores to accidentally advertise.
    if completed and manifest["dataset_kind"] != "development_smoke":
        records = {name: [slots[f"{case['id']}:{name}"]["result"] for case in cases]
                   for name in manifest["systems"]}
        metrics = {}
        if "taxonomy" in records:
            rows = records["taxonomy"]
            categories = {}
            for category in sorted({row["category"] for row in rows}):
                group = [row for row in rows if row["category"] == category]
                categories[category] = {
                    "n_cases": len(group),
                    "exact_label_set_accuracy": sum(row["exact_match"] for row in group) / len(group),
                    "binary_correctness_accuracy": sum(row["correctness_call_matches"] for row in group) / len(group),
                }
            correct_cases = [row for row in rows if row["expected_is_correct"]]
            metrics["taxonomy"] = {
                "needs_clarification_count": sum(r.get("needs_clarification", False) for r in rows),
                "binary_correctness_accuracy": sum(r["correctness_call_matches"] for r in rows) / len(cases),
                "exact_label_set_accuracy": sum(r["exact_match"] for r in rows) / len(cases),
                **score_fn(rows, known_ids), "novel_detection": novelty_fn(rows),
                "by_category": categories,
                "correct_reasoning_cases": len(correct_cases),
                "false_positive_correctness_calls": sum(row["is_correct"] is False for row in correct_cases),
            }
        if "baseline" in records:
            metrics["baseline"] = {"binary_correctness_accuracy": sum(r["correctness_call_matches"] for r in records["baseline"]) / len(cases)}
        metrics["paired_comparison_complete"] = all(name in records for name in SYSTEMS)
        report["metrics"] = metrics
        if manifest["is_subset"]:
            report["claim_note"] = "Selected subset only; not a completed full-dataset benchmark."
    return report


def execute(args, taxonomy_runner, baseline_runner, score_fn, novelty_fn):
    settings, cases, questions, known_ids, manifest = prepare(args)
    if args.plan:
        checkpoint_path = args.run_dir / "checkpoint.json"
        used = 0
        remaining = len(cases) * len(manifest["systems"])
        ceiling = args.max_total_requests or 100
        blocked = False
        if checkpoint_path.exists():
            if not args.resume:
                raise ValueError("A checkpoint exists. Pass --resume; existing results will not be overwritten.")
            checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
            validate_checkpoint(checkpoint, manifest, args.max_total_requests)
            used = len(checkpoint["attempts"])
            ceiling = checkpoint["max_total_requests"]
            remaining = sum(slot["status"] != "succeeded" for slot in checkpoint["slots"].values())
            blocked = any(slot["status"] not in ("pending", "succeeded") for slot in checkpoint["slots"].values()) and not args.retry_failed
        elif args.resume:
            raise ValueError("No checkpoint exists to resume.")
        return {"status": "plan_only", "model": manifest["model"], "selected_cases": len(cases),
                "planned_slots": len(cases) * len(manifest["systems"]), "max_requests": args.max_requests,
                "remaining_slots": remaining, "requests_already_attempted": used,
                "max_total_requests": ceiling, "blocked_without_retry_flag": blocked,
                "next_invocation_request_ceiling": 0 if blocked else min(args.max_requests, max(0, ceiling-used), remaining),
                "requests_this_invocation": 0}
    args.run_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_path = args.run_dir / "checkpoint.json"
    with run_lock(args.run_dir):
        if checkpoint_path.exists():
            if not args.resume:
                raise ValueError("A checkpoint exists. Pass --resume; existing results will not be overwritten.")
            checkpoint = json.loads(checkpoint_path.read_text(encoding="utf-8"))
            validate_checkpoint(checkpoint, manifest, args.max_total_requests)
        else:
            if args.resume:
                raise ValueError("No checkpoint exists to resume.")
            try:
                commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True)
                commit_sha = commit.stdout.strip() if commit.returncode == 0 else None
                status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True)
                worktree_dirty = bool(status.stdout.strip()) if status.returncode == 0 else None
            except OSError:  # Downloaded source ZIPs need not have Git installed.
                commit_sha = None
                worktree_dirty = None
            checkpoint = {
                "schema_version": 1, "created_at": now(), "source_commit_at_start": commit_sha,
                "source_worktree_dirty_at_start": worktree_dirty,
                "python_version": platform.python_version(), "fingerprint": digest(manifest), "manifest": manifest,
                "max_total_requests": args.max_total_requests or 100, "attempts": [], "invocations": [], "status": "ready",
                "slots": {f"{case['id']}:{system}": {"status": "pending", "result": None}
                          for case in cases for system in manifest["systems"]},
            }
        start_count = len(checkpoint["attempts"])
        invocation = {"started_at": now(), "max_requests": args.max_requests, "requests_used": 0}
        checkpoint["invocations"].append(invocation)

        def save():
            invocation["requests_used"] = len(checkpoint["attempts"]) - start_count
            checkpoint["updated_at"] = now()
            report = summarize(checkpoint, cases, known_ids, score_fn, novelty_fn, invocation["requests_used"])
            atomic_json(checkpoint_path, checkpoint)
            atomic_json(args.run_dir / "report.json", report)
            return report

        save()
        runners = {"taxonomy": taxonomy_runner, "baseline": baseline_runner}
        stop = False
        last_attempt = None
        try:
            for case in cases:
                for system in manifest["systems"]:
                    key = f"{case['id']}:{system}"
                    slot = checkpoint["slots"][key]
                    if slot["status"] == "succeeded":
                        continue
                    if slot["status"] != "pending" and not args.retry_failed:
                        checkpoint["status"] = "retry_flag_required"
                        stop = True
                        break
                    if len(checkpoint["attempts"]) >= checkpoint["max_total_requests"]:
                        checkpoint["status"] = "total_budget_exhausted"
                        stop = True
                        break
                    if len(checkpoint["attempts"]) - start_count >= args.max_requests:
                        checkpoint["status"] = "invocation_budget_paused"
                        stop = True
                        break
                    # Validate key before reserving an attempt. Never serialize its value.
                    api_key(settings)
                    if last_attempt is not None:
                        time.sleep(max(0, args.delay_seconds - (time.monotonic() - last_attempt)))
                    # A timeout or process death may still have reached the provider. Count it.
                    attempt = {"number": len(checkpoint["attempts"]) + 1, "slot": key,
                               "started_at": now(), "status": "in_flight"}
                    checkpoint["attempts"].append(attempt)
                    slot["status"] = "in_flight"
                    checkpoint["status"] = "running"
                    save()
                    last_attempt = time.monotonic()
                    try:
                        record = runners[system](case, questions)
                    except KeyboardInterrupt:
                        slot["status"] = attempt["status"] = "interrupted"
                        attempt["finished_at"] = now()
                        checkpoint["status"] = "interrupted"
                        stop = True
                        break
                    except Exception as error:
                        slot["status"] = attempt["status"] = "failed"
                        attempt["error_type"] = type(error).__name__
                        if isinstance(error, DiagnosisValidationError):
                            attempt["validation_reason"] = str(error)
                        status = getattr(error, "status_code", None)
                        if isinstance(status, int):
                            attempt["http_status"] = status
                        attempt["finished_at"] = now()
                        checkpoint["status"] = "provider_or_model_error"
                        stop = True
                        # Raw provider error strings can contain account IDs or request details.
                        print(f"{key}: stopped ({type(error).__name__}); checkpoint saved.", flush=True)
                        break
                    slot["status"] = attempt["status"] = "succeeded"
                    slot["result"] = record
                    attempt["finished_at"] = now()
                    save()
                    print(f"{key}: saved", flush=True)
                if stop:
                    break
        finally:
            invocation["finished_at"] = now()
            if all(slot["status"] == "succeeded" for slot in checkpoint["slots"].values()):
                checkpoint["status"] = "complete"
            report = save()
        return report


def run_cli(taxonomy_runner, baseline_runner, score_fn, novelty_fn):
    arguments = parser()
    args = arguments.parse_args()
    try:
        report = execute(args, taxonomy_runner, baseline_runner, score_fn, novelty_fn)
    except (ValueError, RuntimeError, OSError, KeyError) as error:
        # Configuration errors contain only public setting names, never keys.
        arguments.exit(2, f"Evaluation did not start: {error}\n")
    print(json.dumps(report, indent=2))
    return 0 if report["status"] in ("complete", "plan_only", "invocation_budget_paused") else 2
