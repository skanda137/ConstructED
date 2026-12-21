# Misconception Radar

A physics reasoning workspace: identify the misconception behind an answer, ask a targeted question, and explore the student's next explanation.

The default dashboard is now **React + Remotion Player**, served by a small **FastAPI** backend on http://localhost:8501. The classifier evaluates the student's reasoning before assigning labels. See the [NVIDIA comparison](docs/reasoning-first.md) for measured strengths and limitations. NVIDIA is the locked shipping default; Groq remains an explicit development alternative.

## Run the dashboard on Windows

Use Python 3.11+ and, when rebuilding the frontend, Node.js 22.13+ or 24+.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The handoff ZIP includes a prebuilt `dashboard/dist/`. For a fresh Git checkout, or after frontend edits, build it:

```powershell
cd dashboard
npm ci
npm run build
cd ..
```

Set `NVIDIA_API_KEY` or `GROQ_API_KEY` privately as a Windows **user** environment variable, then start:

```powershell
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Provider nvidia
```

Open http://localhost:8501 and refresh any old Streamlit tab. Provider keys stay on the server; no key belongs in a frontend environment variable or source file.

Choose Groq with `-Provider groq`. Omit the provider to choose the shipping NVIDIA profile. There is no automatic provider fallback. `-Task config` prints provider/model/endpoint without printing a key or making an inference request. `-Provider custom` uses existing `LLM_API_KEY`, `LLM_PROVIDER`, `LLM_MODEL`, and `LLM_BASE_URL` environment variables. Set `PYTHONUTF8=1` when running Python scripts directly on Windows.

## What works

- **Student diagnosis:** eight seed questions or custom questions with reference reasoning, free-text answers, multi-label diagnosis, model confidence, and targeted Socratic follow-ups.
- **Second reply:** a before/after assessment in the feedback panel. Edits clear stale results, including late responses to an older input.
- **Teacher radar:** real saved model outputs on 25 simulated answers, question/student/concept filters, chart and totals that follow the current selection, and CSV export.
- **Concept library:** searchable descriptions and original FCI code/item mappings.
- **Responsive UI:** desktop answer/feedback split, phone layout, native keyboard inputs, focus states, accessible help dialog, and paused motion for reduced-motion preferences.
- **Remotion:** a frame-driven radar illustration in the dashboard. Studio preview: `cd dashboard`, then `npm run studio`. No MP4 export is required.

Diagnosis sessions stay in server memory for up to one hour; restarting the server expires them. Recent analyses are kept only in page memory and clear on refresh.

## Checks

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:PYTHONUTF8 = '1'
.\.venv\Scripts\python.exe -m unittest discover -s tests -q
cd dashboard
npm test
npm run build
```

The offline Python and browser checks use mocks, so they spend no model quota. Browser checks use installed Microsoft Edge (`channel: msedge`); change the Playwright configuration if using another installed browser. A separate live NVIDIA diagnosis and follow-up were verified in the redesigned interface. These small checks establish connectivity and workflow, not benchmark accuracy.

## Evidence and limits

The historical 42-case synthetic report remains unchanged in `data/eval_results.json`: 25 exact matches (59.5%), macro F1 about 0.83, one failure. These results do **not** benchmark the current NVIDIA model. The later quota-interrupted Groq run is retained separately as `data/eval_results_partial.json` and is not a valid completed comparison.

The 25 classroom examples are authored, simulated responses analyzed with Groq. They are not real student observations. Confidence is self-reported, categories can overlap, and a correct next reply does not establish durable learning. Diagnosis prompts and parsing remain unchanged through Day 1; model transport settings are now explicit and shared with evaluation.

## Other entry points

The original Streamlit UI is retained at port 8502:

```powershell
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Task legacy
```

Day 1 adds a shared model profile and checkpointed evaluator. Start with a no-call plan:

```powershell
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Task smoke -EvalRun my-smoke -MaxRequests 1 -TotalRequests 2 -Plan
```

Remove `-Plan` to send at most one request; add `-Resume` on later invocations. The completed run spends zero requests when resumed. Partial runs do not publish aggregate scores, and historical reports are never overwritten. See [the evaluation guide](docs/day1-model-and-evaluation.md) before any full run. The [original benchmark](docs/nvidia-final-evaluation.md) is preserved separately from later runs.

`-Task classroom` and `-Task custom-tests` are separate live scripts, not checkpointed benchmark runners. They also use the shared model transport with SDK retries disabled. Provider keys remain private.

See [docs/deployment.md](docs/deployment.md), [docs/local-test-report.md](docs/local-test-report.md), [DESIGN.md](DESIGN.md), and [docs/design-skill-notes.md](docs/design-skill-notes.md). [Try the public dashboard](https://constructed.onrender.com). The free service may take a moment to wake up. The dashboard redesign was merged through PR #1. Day 1 model/evaluation work is delivered as a separate review branch.

### Days 2–3 reliability update

The shipping diagnosis now verifies verbatim evidence quotes and abstains with a clarification question when reasoning is insufficient. See [implementation, validation, failure accounting, and remaining gates](docs/day23-evidence-and-clarification.md). Saved historical accuracy does not describe this changed pipeline.
