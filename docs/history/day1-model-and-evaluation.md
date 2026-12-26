# Day 1: model consistency and safe evaluation

## Shipped configuration

`config/model_profiles.json` is the shared source for the launcher, Python classifier transport, dashboard metadata, and evaluator. The shipping profile is NVIDIA:

- Endpoint: `https://integrate.api.nvidia.com/v1`
- Model: `nvidia/nemotron-3.5-lightning-30b-a3b`
- Temperature: 0.2; top-p: 1.0
- Maximum output tokens: 4096
- Request timeout: 90 seconds
- SDK retries: 0

The launcher defaults to this profile, without automatically switching to Groq. Groq and custom profiles remain explicit development options, but the evaluation harness refuses them. Conflicting endpoint/model/provider environment overrides are rejected. The profile pins the requested identifier and parameters, not immutable provider-hosted model weights. No such weights snapshot is exposed here.

Provider credentials stay in the server environment. They are not fields in serializable configuration, fingerprints, checkpoints, or reports.

## Day 1 live verification

The two authored development cases in `data/day1_smoke_cases.json` ran on the locked NVIDIA profile. Separate invocations consumed **1, 1, then 0** requests: save one result and pause; resume only the missing result; resume the completed run without making another request. Both case outputs matched the intended development labels. These two examples are not an educational-accuracy benchmark, so the smoke report intentionally contains no aggregate accuracy.

The published verification snapshot is `data/day1_smoke_results.json`. Full local checkpoints are under ignored `runs/day1-smoke-v1/`. The dashboard's `/api/bootstrap` returns the same public model configuration as the evaluator. A server restart is required after changing Python code or the launch environment.

## Reproduce the small smoke check

Choose a fresh run name, then run these commands from the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Task smoke -EvalRun another-smoke -MaxRequests 1 -TotalRequests 2 -Plan
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Task smoke -EvalRun another-smoke -MaxRequests 1 -TotalRequests 2
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Task smoke -EvalRun another-smoke -MaxRequests 1 -TotalRequests 2 -Resume
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Task smoke -EvalRun another-smoke -MaxRequests 1 -TotalRequests 2 -Resume
```

The first command is a no-call plan. The next three should spend 1, 1, and 0 inference attempts if both initial responses succeed. A real failure is retained, not rewritten to make that sequence appear successful.

## Checkpoint and budget rules

- `--max-requests` is required and caps attempted requests in one invocation. The launcher defaults to two.
- `--max-total-requests` fixes the lifetime ceiling for that run directory. It defaults to 100, must be the same on resume, and includes failures and interrupted requests.
- Each attempt is saved as `in_flight` **before** the model call. Its result or failure is then saved atomically. This does not guarantee saving an answer if the disk fails; an interrupted reservation is conservatively treated as spent.
- Successful classifier/baseline slots are never requested again on resume. Baseline failure cannot discard a successful taxonomy diagnosis.
- On any model/provider error, stop immediately. No automatic retry or provider fallback occurs. To retry a failed or interrupted slot, pass both `--resume` and `--retry-failed`; the retry consumes another attempt. Check provider availability before retrying.
- A process death leaves a reservation that also requires explicit retry. An OS-backed run-directory lock prevents two evaluators writing the same checkpoint and is released on process termination.
- Model settings, exact application/evaluator source bytes, SDK versions, selected cases, question bank, and taxonomy are fingerprinted. A mismatch refuses resume rather than combining incompatible outputs. Even formatting changes to fingerprinted source require a new run directory.
- Partial runs have `metrics: null`. Complete subset runs are marked as subsets. A paired comparison requires successful results from both systems for every selected case. Failed-attempt counts remain visible even after an explicit successful retry.
- Run files are local and ignored by Git. Raw provider error messages and keys are not saved. Keep real student data private.

These limits cover this evaluator, not unrelated dashboard use, other run folders, other devices, or the provider account's overall token allowance. Output-token caps are not a monetary spending guarantee.

## Full evaluation: deferred until the pipeline freezes

Do not run the full benchmark during Day 1. Evidence validation and clarification will change the pipeline on Days 2–3; existing smoke runs will correctly refuse to resume after those edits.

After the final pipeline freezes, plan a fresh run:

```powershell
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Task eval -EvalRun final-pipeline-v1 -MaxRequests 8 -TotalRequests 100 -Plan
```

Remove `-Plan` only when ready. The original 42 cases with two systems require 84 successful attempts, before any explicitly requested retries. Resume in bounded chunks with `-Resume`, inspect failures, and do not combine Groq and NVIDIA outputs. More detailed case sets can be supplied directly through `python eval.py --cases PATH --run-dir PATH --max-requests N` after configuring the environment.

The harness writes only `checkpoint.json` and `report.json` in the chosen run directory. It never overwrites the historical `data/eval_results.json`.

## Tests and next scope

31 offline Python tests and five browser tests passed. The new checks cover request reservation, both budget ceilings, no duplicate requests, quota/timeout/JSON failures, interrupted calls, model/data drift, corrupt checkpoints, directory locking, missing credentials, and disabled SDK retries. These are software checks, separate from educational accuracy.

Day 2 is evidence substring validation and needs-clarification behavior. Neither feature nor the optional transfer question has been added in Day 1. Public deployment and an independently labeled evaluation remain pending.
