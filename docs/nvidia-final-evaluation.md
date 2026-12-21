# Final NVIDIA authored-case evaluation

The corrected public deployment uses the same NVIDIA model with thinking explicitly disabled. The initial configuration stopped after four attempts with two successes; that run is preserved independently. The replacement evaluation used identical prompts, source and model parameters throughout the original checkpoint and continuation shards.

- Dataset: 42 authored synthetic cases, 84 planned taxonomy/baseline slots.
- Coverage: 81/84 valid outputs, 3 terminal validation failures, 0 pending.
- Provider attempts: 93/100 allowed, 12 failed attempts. Each slot received at most two attempts including the original run.
- First-attempt validity: 75/84.
- Taxonomy exact label-set accuracy on 39/42 usable taxonomy outputs: 51.3%.
- Taxonomy binary correctness on those usable outputs: 89.7%.
- Macro F1 on usable taxonomy outputs: 69.9%.
- Baseline binary correctness on 42/42 usable baseline outputs: 90.5%.
- Paired binary comparison on 39/42 cases having both valid outputs: taxonomy 89.7%; baseline 89.7%.
- Clarification abstentions in valid taxonomy outputs: 0.

Failed slots: c1:taxonomy, c4:taxonomy, c7:taxonomy.

Scores are conditional on usable responses. Failed outputs are accounted separately, and the paired comparison is limited to cases with both valid outputs. All original failures and explicit retries remain visible in the records. The benchmark assesses agreement with authored labels rather than learning effectiveness. Independent labels are due December 24 per the user's report.

The public functional check completed diagnosis, follow-up and transfer requests in 2.51, 1.64 and 3.49 seconds. The initial and follow-up judgments matched the intended reasoning; the model incorrectly labeled a sound near-transfer answer. This illustrates the remaining educational accuracy limitation even though the hosted transport error is resolved.

## Reproduction and checkpoint policy

The original direct-mode run stopped after validation failures. The continuation is explicit and read-only with respect to the original checkpoint. It verifies the full original manifest and checks each shard's model, pipeline hashes, question and taxonomy hashes, SDK versions and exact case data. Each slot receives at most two total attempts, and provider errors stop the continuation. A completed continuation rerun returned the same 93 attempts and three failed slots without spending another request.

To resume this exact local run:

```powershell
$env:PYTHONPATH = (Get-Location).Path
.venv/Scripts/python.exe scripts/continue_evaluation.py --original runs/nvidia-final-direct-v2 --continuation runs/nvidia-final-direct-v2-continuation
```

The raw combined records are retained in data/nvidia_final_direct_records.json. The machine-readable report is data/nvidia_final_direct_report.json. The initial interrupted configuration and public functional check are separately recorded.
