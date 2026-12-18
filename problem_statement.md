# Misconception Radar

An AI-assisted mechanics tutor that identifies reasoning errors instead of returning only a correctness label. An existing language model uses eight categories mapped to Force Concept Inventory codes, explains detected errors, and asks a targeted Socratic question. No custom model was trained.

The Streamlit interface supports eight seed questions and custom questions with supplied correct reasoning. A second diagnosis assesses the student's next reply. The teacher radar chart aggregates model judgments across 25 simulated responses; those generated results are now included.

## Evaluation

The new evaluation was interrupted by Groq quota limits. 9 of 42 cases recorded a failure: one token-rate limit and eight requests-per-day limit failures. Only 33 taxonomy and 33 baseline records were produced. The harness flagged this run as unreliable. **Do not publish its aggregate scores or claim a fair-comparison result.**

Partial outputs, including actual binary correctness flags, are retained in `data/eval_results_partial.json` for inspection. The classifier prompt and original 42 cases were unchanged. Complete the missing predictions after quota becomes available before assessing the comparison.

The dashboard keeps the original historical report in `data/eval_results.json`, also preserved byte-for-byte as `data/eval_results_historical.json`: 25/42 exact matches (59.5%), macro F1 about 0.83, one failed case. These historical authored synthetic results do not establish performance on real students.

## Limits and next steps

Overlapping force categories can yield extra labels, novel errors remain difficult, and live follow-up judgments were inconsistent. Confidence is self-reported. A correct next reply does not demonstrate lasting learning. All evaluation and classroom examples are authored or simulated, not real student observations. Public deployment is pending; future validation needs independent student data and delayed assessment.
