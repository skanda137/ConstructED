# Days 2–3: evidence and clarification

Implemented on December 20, 2026. This changes the diagnosis prompt/schema, so earlier reports are historical and cannot benchmark the new pipeline. No full 84-call evaluation has been run or scheduled.

## Strict evidence contract

Every known or novel misconception needs `evidence_quote`: a nonempty, case-sensitive, contiguous substring of the text currently being assessed. Initial diagnoses verify against the submitted answer; follow-ups verify against the current reply only. Missing quotes, paraphrases, altered case, whitespace-only quotes, or evidence found only in an earlier answer fail the entire diagnosis. There is no silent removal or fallback to the whole answer. The API returns a sanitized 502 and creates no initial session on failure. Quotes are displayed as safe React text with highlights, including repeated/overlapping matches. This verifies provenance, not the educational validity of the interpretation.

The parser also requires real JSON booleans, finite confidence in [0,1], known/nonduplicate IDs, required text fields, and consistent correctness/label/question combinations.

## Clarification is an abstention

`needs_clarification=true` requires `is_correct=null`, no misconception labels, no Socratic nudge, and a nonempty neutral `clarification_question`. Briefness alone is not a deterministic threshold; the model decides whether the reasoning is sufficient. The UI invites an explanation and can then begin diagnosis and the Socratic loop. A Socratic reply can also request clarification. API sessions retain the current clarification context. The legacy Streamlit view presents the clarification question and quotes, but the React dashboard is the shipping interface.

The evaluator records clarification separately and counts it as neither an exact-label-set success nor a correct binary decision, even when expected labels are empty. It remains in the fixed denominator of successfully completed evaluations. `needs_clarification_count` reports abstentions; they are not transport failures or false positive incorrectness calls. This preserves visibility instead of dropping inconvenient cases.

## Empty responses and failure accounting

A literal empty string, whitespace, or `None` raises a model-output validation error on both taxonomy and baseline paths. One attempt is consumed, the inference slot is failed, execution stops, and aggregate metrics remain null. Resume without `--retry-failed` spends no further requests. There is no SDK retry or provider fallback. Explicit retries remain in `attempt_outcomes` and the lifetime budget.

Reports expose `failed_cases` (distinct case IDs), `n_failed_cases` (distinct cases), and `n_failed` (current failed inference slots). A case may have both taxonomy and baseline slots. Partial results never enter a published accuracy denominator. A valid but wrong diagnosis is different: it is a scored miss in a completed evaluation.

## Verification and limits

- 41 offline Python tests passed; 8 browser tests passed. Dashboard build, TypeScript, and lint passed.
- Four real NVIDIA requests returned schema-valid results: a bare answer requested clarification; the clarification produced a supported misconception quote; a subsequent sound reply was accepted; a separate sound initial explanation was accepted. These are authored development checks, not an educational benchmark. See `data/day23_live_check.json`.
- The earlier 12-request sequential NVIDIA transport probe took about 307 seconds with zero observed 429s or timeouts, but one empty response. The transport probe intentionally did not parse/grade content. Its completion is not 12 usable diagnoses and does not prove daily/token capacity or an 84-call run will succeed. See `data/nvidia_rate_probe.json`.
- Browser evidence screenshots use explicitly mocked model responses for repeatable UI checks; they are not screenshots of a live model study.
- NVIDIA model aliases are configuration-pinned, not immutable weight snapshots.

## Remaining gates and scope

A reviewer request copy was sent to the user for forwarding. No outside reviewer is secured, no turnaround date is committed, and no independent labels have been produced. The full evaluation remains on hold until an actual reviewer commits to a date and the final pipeline (including the fresh-question feature) is frozen. Empty-response failure handling is now verified.

Next: author the eight near-transfer questions and implement the fresh-question check. Then run the checkpointed evaluation against the final pipeline, deploy, add the eight hand-authored teacher actions, and finish the video/write-up. These later deliverables are not claimed complete here.
