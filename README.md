# ConstructEd 2026 — "Misconception Radar"

**Track:** Machine Learning/AI Workflow (also fits "Understand and Diagnose" theme)
**Deadline:** Dec 29, 2026 @ 11:15am IST — 11 days from kickoff (Dec 17)

## The idea, one line
Most tools grade whether a student's answer is right or wrong. Misconception
Radar diagnoses *why* it's wrong — classifies a student's free-text answer
against a known taxonomy of conceptual misconceptions (starting with
Newtonian mechanics, grounded in the Force Concept Inventory literature),
then generates a targeted Socratic follow-up instead of a generic
"incorrect, try again."

## Why this scopes well for 2 people / 11 days
- The taxonomy is literature-backed (FCI), not invented from scratch —
  satisfies "clarity and significance of problem" (30% of score) with real
  citations, not vibes.
- The core pipeline is one LLM call + a structured prompt, not a trained
  model — buildable in days, not weeks.
- The demo is a single Streamlit page — no infra, no auth, no deploy
  headaches, runs from `streamlit run app/streamlit_app.py`.
- "Depth of evaluation and planning" (20%) is answered by the write-up
  (`docs/problem_statement.md`), not by extra code.

## 11-day plan
| Day | Owner split suggestion | Deliverable |
|---|---|---|
| 1 (today) | Both | Lock subject domain + 8-10 misconceptions, write problem statement draft |
| 2-3 | Backend person | `classifier.py`: prompt + classification + remediation generation, tested against 15-20 sample answers |
| 4-5 | Frontend/content person | Build question bank (8-10 conceptual questions), sample "wrong" answers for each misconception, start Streamlit UI |
| 6-7 | Both | Wire UI to classifier, fix misclassifications, add confidence display |
| 8 | Both | Record 3-5 min demo video (show 2-3 live diagnoses) |
| 9 | Both | Write/polish `docs/problem_statement.md` — problem, solution, evaluation plan, limitations, future work |
| 10 | Both | Buffer: bug fixes, re-record video if needed |
| 11 (Dec 28-29 AM) | Both | Final repo cleanup, submit on Devpost before 11:15am IST Dec 29 |

## Stack
- Python 3.11, Streamlit for UI
- Any LLM API (Anthropic/OpenAI) behind one function in `classifier.py` —
  swap providers by changing one env var, not the code
- No database needed — question bank + misconception taxonomy are static JSON

## Setup
```bash
pip install -r requirements.txt
export LLM_API_KEY=your_key_here
export LLM_PROVIDER=anthropic   # or openai
streamlit run app/streamlit_app.py
```
