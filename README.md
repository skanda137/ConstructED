# Misconception Radar

A physics reasoning workspace: identify the misconception behind an answer, ask a targeted question, and explore the student's next explanation.

[Try it live](https://constructed.onrender.com) (the free host may take a moment to wake) · [Write-up](docs/devpost-draft.md) · [Results](docs/reasoning-first.md)

A student can reach the right answer through a wrong idea. This app judges the reasoning separately from the conclusion, quotes the student's words as evidence, and asks a question that helps them correct it.

```mermaid
flowchart LR
  A[Student answer] --> B{Any reasoning?}
  B -- no --> C[Ask for reasoning]
  B -- yes --> D[NVIDIA Nemotron]
  D --> E{Valid labels and exact quotes?}
  E -- no --> F[Show an error, no diagnosis]
  E -- yes --> G[Diagnosis and Socratic question]
  G --> H[New reasoning]
  H --> I[Fresh question]
```

React and TypeScript frontend, FastAPI backend, NVIDIA Nemotron by default. Groq is an explicit development option.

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

The offline Python and browser checks use mocks, so they spend no model quota. Browser checks use installed Microsoft Edge (`channel: msedge`); change the Playwright configuration if using another installed browser.

## Evidence and limits

We ran the current prompt on two sets of explanations we wrote. Failed outputs count as misses.

| | 42 original cases | 32 new cases |
|---|---:|---:|
| Sound answers accepted | 10/10 | 24/24 (8 cases, 3 runs) |
| Right answer, wrong reason: caught | 5/8 | 21/24 (8 cases, 3 runs) |
| Exactly the right labels | 26/42 | 29/32 (1 run) |

These are development results. We tuned on the first set, and no one outside the team has confirmed the labels on either. Use the tool to guide discussion, not to grade.

See the [before and after comparison](docs/reasoning-first.md), the [evaluation plan and result](docs/evaluation-plan.md) and the [latest reliability changes](docs/offline-reliability.md).

The 25 classroom examples are simulated responses analyzed earlier with Groq. Confidence is reported by the model itself. A correct next reply does not show lasting learning. Older Groq results in `data/eval_results.json` describe a different model.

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

See also [deployment](docs/deployment.md), [design](DESIGN.md) and the [submission kit](docs/submission-kit.md).
