# Dashboard redesign handoff

## Current result

The redesigned React dashboard runs at http://localhost:8501, served by FastAPI. The previous Streamlit interface is preserved as `run-local.ps1 -Task legacy` at port 8502. Refresh the previous browser tab to load the new frontend.

The interface now includes a task-oriented sidebar, bounded Remotion radar introduction, paired answer and diagnosis panels, custom-question mode, sample-answer insertion, targeted follow-up feedback, a filtered teacher radar and distribution view, CSV export, and a searchable concept library.

## Validation and review

- Production TypeScript/Vite build passed.
- 13 Python tests passed: seven new API tests and six existing UI/metric regression checks.
- Five browser tests passed: student/follow-up flow, custom inputs and quota-error recovery, teacher filtering/export, phone navigation/library/dialog/reduced-motion, and late-result invalidation.
- One real NVIDIA diagnosis and one follow-up were submitted through the redesigned page. The ball-at-the-top answer was classified as velocity/acceleration confusion; the corrected explanation was accepted and displayed as improved reasoning.
- Desktop and phone screenshots were reviewed. The first review found a mobile submit-button overlap; moving the button into normal flow resolved it. The independent reviewer's final scoped verdict was **ship** with no remaining material findings.
- The Impeccable detector returned no findings. Its generic first-viewport checker flags an intentional disabled submit button as a no-op on an empty form. At phone size the submit button is naturally below the initial fold, following the full input rather than covering it. Browser tests verify the button works after valid input.
- Dependency audit returned zero vulnerabilities after aligning a transitive patch version. Provider credentials were checked for absence from the deliverable archive.

The procedural Remotion graphic is one generated group, with geometry controlled by source rather than independently editable particle layers. It has a pause control and respects reduced motion. No video export, audio, geographic map, or caption processing was added.

## Preserved boundaries

The classifier, its prompts, original benchmark cases, historical scores, and saved classroom results are preserved. The teacher chart labels the 25 responses as simulated and the backend keeps provider keys private. No new model-quality benchmark is claimed. Nothing has been pushed to GitHub or publicly deployed.

## Remaining limits

Use a public backend host for deploying the React UI; Streamlit Community Cloud only hosts the retained legacy interface. Review model judgments before educational use. Real-student validation and long-term learning evaluation remain unperformed. Physical phone keyboard behavior was not tested on an actual handset; responsive viewport, focus, and input interactions were tested in a browser.

---

## Earlier setup and testing record

# Live setup and test handoff

Updated December 18, 2026. Changes remain local: no GitHub push or public deployment.

## Current NVIDIA setup

NVIDIA_API_KEY and GROQ_API_KEY remain separately stored as Windows user environment variables. Neither key is in the source or output archive. The launcher selects NVIDIA when both are configured. To explicitly choose a provider:

```powershell
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Provider nvidia
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Provider groq
```

Stop the running app before launching another provider on port 8501. Add `-Task config` to inspect the selected provider, model, and endpoint without displaying a key or making model calls. `-Provider custom` retains manually configured LLM environment settings.

NVIDIA uses `https://integrate.api.nvidia.com/v1` and `nvidia/nemotron-3.5-lightning-30b-a3b`, selected from the account's available-model list. Setup used three inference requests: one direct ball-at-the-top diagnosis and a two-request live elevator UI flow. The ball example was classified as velocity/acceleration confusion; the elevator example was classified as motion-implies-force and its corrected follow-up was accepted. The teacher chart also rendered from its saved Groq-generated batch.

Six offline regression checks passed, and the restarted server returned HTTP 200 on its health endpoint. These small setup checks establish connectivity and workflow, not benchmark accuracy. Groq's historical and partial benchmark reports remain unchanged. The sidebar identifies the live provider and labels saved benchmark results as historical.

NVIDIA reference: https://build.nvidia.com/nvidia/nemotron-3.5-lightning-30b-a3b

## Earlier Groq setup and evaluation

The Windows user key was read without printing or copying it into project files. The app was restarted at http://localhost:8501 and its health endpoint returned HTTP 200. The teacher chart now reads all 25 generated simulated-student diagnoses.

Six offline regression checks passed. A separate Streamlit AppTest exercised the actual custom-question widgets, Diagnose button, follow-up reply, and teacher chart using live model calls, without mocks. This is an automated UI-flow check, not a manual browser test.

## Fresh smoke checks

Four fresh authored examples completed: 3/4 matched their expected label sets exactly. The ice-puck case included the expected impetus label plus an extra motion-implies-force label. All three prepared corrected replies were accepted in the direct smoke run. These examples are separate from the original 42-case benchmark.

The additional live interface run completed without a page exception and rendered the teacher chart, but its prepared correct elevator reply was marked incorrect. That result is retained in `data/live_ui_results.json`; this inconsistency is a model limitation, not a passing assessment of educational accuracy.

## Benchmark

The new evaluation was interrupted by Groq quota limits. 9 of 42 cases recorded a failure: one token-rate limit and eight requests-per-day limit failures. Only 33 taxonomy and 33 baseline records were produced. The harness flagged this run as unreliable. **Do not publish its aggregate scores or claim a fair-comparison result.**

Partial outputs, including actual binary correctness flags, are retained in `data/eval_results_partial.json` for inspection. The classifier prompt and original 42 cases were unchanged. Complete the missing predictions after quota becomes available before assessing the comparison.

The dashboard keeps the original historical report in `data/eval_results.json`, also preserved byte-for-byte as `data/eval_results_historical.json`: 25/42 exact matches (59.5%), macro F1 about 0.83, one failed case. These historical authored synthetic results do not establish performance on real students.


## Changes included

Stale diagnoses clear when inputs change; initial/follow-up model errors stay on the page without a traceback. Confidence is labeled as uncalibrated and follow-up wording concerns immediate reasoning. The teacher view is read-only and labels simulated data. Classroom precomputation and evaluation request spacing is configurable.

The classifier, its prompts, and the original 42 cases remain unchanged. The harness now stores actual binary correctness flags and includes supported zero-F1 classes in its macro average. Historical results are retained separately. README, project statement, deployment guide, and an unsubmitted Devpost draft are included.

## Remaining

- Groq reached its request quota during the earlier benchmark. The app now uses NVIDIA for live diagnosis; Groq availability has not been rechecked.
- Complete the missing benchmark predictions after quota is available; the fair comparison remains pending.
- Manually inspect custom-question and teacher views in a browser; check the model's wording and incorrect judgments.
- Review and publish source changes to an agreed GitHub branch, configure deployment secrets, deploy, and verify the public URL.
- Independently label real student responses and test delayed understanding before making learning-effectiveness claims.

No model key is included in the handoff. Public deployment remains pending.
