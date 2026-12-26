# Reasoning-first NVIDIA evaluation

On 42 authored explanations the original NVIDIA classifier accepted three of ten sound answers, flagged four and returned three unusable results. After tuning, it accepted all ten. Novel-error recall rose from 0/6 to 3/6 with one false alarm. Only one of the six received exactly the intended label. Two had extra labels.

The cost was three wrongly accepted explanations among eight with a right answer for the wrong reason. The model accepted a lingering push, an imagined force needed for motion and an appeal to a law that retained an incompatible intuition. The previous version rejected all eight. We use the tool to guide discussion and would avoid automatic grading.

Across 38 cases usable in both versions, exact label matches increased from 20 to 23 and binary judgments from 34 to 35. These cases were used for tuning. Independent labels are pending.
## Results and audit trail

| Measure | Prior NVIDIA | Revised NVIDIA |
|---|---:|---:|
| Usable taxonomy results | 39/42 | 41/42 |
| Sound answers falsely flagged | 4/7 usable | 0/10 usable |
| Incorrect reasoning caught | 32/32 usable | 28/31 usable |
| Novel recall | 0/6 | 3/6 |
| Novel precision | No predictions | 3/4 |
| Exact label set | 20/39 (51.3%) | 26/41 (63.4%) |
| Binary correctness | 35/39 (89.7%) | 38/41 (92.7%) |
| Macro F1 | 69.9% | 76.8% |

The revised classifier returned 37 usable results on first attempts. Five explicit retries recovered four more. Compound case p1 failed twice, for 47 requests overall. Excluding c5 gives 9/9 sound, 25/40 exact and 37/40 binary. The false novel prediction was r4. We missed r5, n3 and n4. We found n1, r8 and n2, adding unwanted labels to the last two. Previously exact cases s6, e2, e4, r2 and r6 regressed.

The [manifest](../../data/nvidia_reasoning_v8_manifest.json), [records](../../data/nvidia_reasoning_v8_records.json) and [report](../../data/nvidia_reasoning_v8_report.json) cover this final candidate only. Earlier development calls are separate. In particular, an intermediate version accepted all ten sound cases but missed all six novel errors. Other exploratory runs ended early on invalid outputs or connection failure.

Run the saved-results checks offline with `python -m unittest discover -s tests`. To repeat with a configured NVIDIA key, use a fresh directory and `python eval.py --systems taxonomy --run-dir runs/new-eval --max-requests 42 --max-total-requests 52 --delay-seconds 1`. After a validation stop, `python -m scripts.continue_evaluation --original runs/new-eval --continuation runs/new-eval-rest` allows one validation retry per slot. For the contrast set pass `--cases data/reasoning_contrasts.json` to both commands and use separate directories with 12 initial and 16 maximum calls.

## What changed

The tutor now explains the student's current claim before choosing a label. It checks for a specific false assertion, distinguishes rejected ideas from endorsed ones, and matches the cause and direction of an error against eight short definitions. An unfamiliar cause can be marked novel. The initial diagnosis, reply, and fresh-question check share the same rules and still use one model call each. Invalid evidence remains a hard failure.

## Scope and limitations

These are development results on authored answers. We inspected the original errors and tuned the prompt using them. The novel examples in the rubric explicitly address types of mistakes in this set. We also used the extra cases during iteration. Neither set measures generalization to students. The independent review set was kept out of tuning.

We preserved the [earlier NVIDIA evaluation](nvidia-final-evaluation.md), questions, labels, and provider settings. The new run evaluates only the taxonomy classifier. No new generic baseline was run. A validation failure can receive one recorded retry during evaluation. The deployed tutor makes no automatic retries. A recovered output can therefore make the evaluation look better than first-try classroom use.

One benchmark label needs review. In c5 the student says both gravity and tension point toward the center of a horizontal circle. Gravity points down. For a conical pendulum the vertical tension component balances gravity and the net force points inward. The original reference is ambiguous. We retained the original score and show a sensitivity check without c5. A reviewer should adjudicate it before changing the key.

## Extra cases

The [12 contrast cases](../../data/reasoning_contrasts.json) group a sound answer, a familiar error and a novel error for each of four questions. All four sound answers were accepted and all four novel errors were identified. Two familiar errors (b2 and d2) failed validation twice. The other two were correctly classified. That is 10 exact usable results from 12 planned cases and 14 requests. [Report](../../data/nvidia_contrast_v8_report.json) and [records](../../data/nvidia_contrast_v8_records.json).
