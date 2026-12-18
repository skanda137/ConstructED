# Misconception Radar

A physics reasoning workspace: identify the misconception behind an answer, ask a targeted question, and explore the student's next explanation.

The default dashboard is now **React + Remotion Player**, served by a small **FastAPI** backend on http://localhost:8501. The existing Python classifier, prompts, taxonomy, and historical evaluation files are preserved. NVIDIA is the default when its key is configured; Groq remains an explicit alternative.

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

Choose Groq with `-Provider groq`. Omit the provider to choose NVIDIA first, then Groq if only that key exists. `-Task config` prints provider/model/endpoint without printing a key or making an inference request. `-Provider custom` uses existing `LLM_API_KEY`, `LLM_PROVIDER`, `LLM_MODEL`, and `LLM_BASE_URL` environment variables. Set `PYTHONUTF8=1` when running Python scripts directly on Windows.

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

The 13 Python checks and 5 browser checks use mocks, so they spend no model quota. Browser checks use installed Microsoft Edge (`channel: msedge`); change the Playwright configuration if using another installed browser. A separate live NVIDIA diagnosis and follow-up were verified in the redesigned interface. These small checks establish connectivity and workflow, not benchmark accuracy.

## Evidence and limits

The historical 42-case synthetic report remains unchanged in `data/eval_results.json`: 25 exact matches (59.5%), macro F1 about 0.83, one failure. These results do **not** benchmark the current NVIDIA model. The later quota-interrupted Groq run is retained separately as `data/eval_results_partial.json` and is not a valid completed comparison.

The 25 classroom examples are authored, simulated responses analyzed with Groq. They are not real student observations. Confidence is self-reported, categories can overlap, and a correct next reply does not establish durable learning. The classifier has not been retuned during this redesign.

## Other entry points

The original Streamlit UI is retained at port 8502:

```powershell
powershell -ExecutionPolicy Bypass -File .\run-local.ps1 -Task legacy
```

Batch scripts remain available with `-Task classroom`, `-Task custom-tests`, and `-Task eval`. The full eval can make up to 84 provider requests and overwrite `data/eval_results.json`; preserve previous results and check quota first. Default batch spacing is 2.1 seconds and can be increased with `LLM_REQUEST_DELAY`.

See [docs/deployment.md](docs/deployment.md), [docs/local-test-report.md](docs/local-test-report.md), [DESIGN.md](DESIGN.md), and [docs/design-skill-notes.md](docs/design-skill-notes.md). Public deployment remains pending. Source changes are delivered on the `codex/dashboard-redesign` review branch.
