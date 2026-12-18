# Devpost draft — not submitted

## Inspiration

A wrong answer can hide a consistent mental model: motion needs a continuing force, heavier objects fall faster, or zero velocity implies zero acceleration. We wanted feedback that identifies the reasoning error and invites the student to reconsider it.

## What it does

Misconception Radar takes a free-text response to a conceptual mechanics question, identifies one or more misconception categories, explains the error, and asks a targeted Socratic follow-up. Students can reply to receive an updated assessment. Teachers can inspect misconception frequencies over a simulated class once batch analysis is generated.

## How we built it

Python, Streamlit, Plotly, and an existing language model through Anthropic or an OpenAI-compatible API. Eight curated misconception categories are mapped to Force Concept Inventory codes. The interface supports eight seed questions and custom questions with supplied reference reasoning. Structured JSON connects classification to the interface.

## What we measured

The new evaluation was interrupted by Groq quota limits. 9 of 42 cases recorded a failure: one token-rate limit and eight requests-per-day limit failures. Only 33 taxonomy and 33 baseline records were produced. The harness flagged this run as unreliable. **Do not publish its aggregate scores or claim a fair-comparison result.**

Partial outputs, including actual binary correctness flags, are retained in `data/eval_results_partial.json` for inspection. The classifier prompt and original 42 cases were unchanged. Complete the missing predictions after quota becomes available before assessing the comparison.

The dashboard keeps the original historical report in `data/eval_results.json`, also preserved byte-for-byte as `data/eval_results_historical.json`: 25/42 exact matches (59.5%), macro F1 about 0.83, one failed case. These historical authored synthetic results do not establish performance on real students.

## Challenges and learning

Overlapping passive-force categories can cause extra labels. Matching a final answer is easier than diagnosing all the reasoning behind it, and right-answer/wrong-reasoning cases remain difficult. Model confidence and an improved next reply should not be presented as proof of durable learning.

## Next steps

Manually inspect the generated demo and its model errors, publish a working public deployment, collect independently labeled student responses, and measure delayed understanding. The 25-response simulated-class analysis and four fresh direct smoke examples have run; a real-model automated UI flow also completed, with an inconsistent follow-up judgment retained in the test report. No public deployment is claimed.
