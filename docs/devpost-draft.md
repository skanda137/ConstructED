# Submission draft

## Inspiration
Students can give a correct final answer for the wrong reason, or reveal several competing misconceptions at once. Misconception Radar helps teachers and learners explore the reasoning behind a response.

## What it does
A learner answers a conceptual mechanics question and receives a diagnosis grounded in eight documented misconception categories. Each detected misconception requires a verbatim triggering phrase that is checked against the actual response. Insufficient explanations trigger a neutral clarification question. A targeted Socratic follow-up invites the learner to reconsider their reasoning. After a sound reply, a fresh problem checks immediate application of one concept in a new context.

The teacher radar summarizes a simulated class of 25 authored explanations and offers team-authored discussion prompts, activities, and counterexamples. Teachers can filter responses and export the selection as CSV.

## How we built it
React, TypeScript, Vite, Remotion, FastAPI, Python, and NVIDIA's OpenAI-compatible inference endpoint. Structured responses use strict validation and server-side API credentials. The app uses eight misconception categories mapped to the Force Concept Inventory, eight seed questions, and eight authored near-transfer questions.

## Challenges
A provider quota failure interrupted a historical evaluation. The current evaluator reserves inference attempts before calling the model and checkpoints each result. Empty or malformed model responses stop execution and require explicit retry. Invalid evidence quotes fail validation. Model confidence remains self-reported.

## What we measured
Our weakest result was recognition of correct reasoning. Of ten authored sound explanations, NVIDIA accepted three, falsely flagged four, and produced unusable outputs on three. Among the seven usable outputs, correct recognition was 42.9% (3/7). This matters because a learner can reason correctly and still receive an incorrect misconception label. Novel-error recall was 0/6: all six expected unfamiliar errors were assigned known categories.

The full authored-case evaluation covered 42 cases and 84 taxonomy/baseline slots. It produced 81 usable outputs and three terminal validation failures over 93 actual requests. First-attempt validity was 75/84. Exact taxonomy label-set agreement was 51.3% on 39 usable taxonomy outputs. On 39 paired usable cases, binary correctness was 89.7% for both the taxonomy and generic baseline. Incorrect-reasoning cases dominate that aggregate, so the category results above are essential to interpreting it.

The sound-reasoning sample is small: one judgment changes the 3/7 rate by about 14 percentage points. Historical Groq results came from a different model and pipeline. The current evaluation measures agreement with authored labels. Independent reviewer labels are due December 24.

Public diagnosis, follow-up, and transfer requests completed in approximately 2–4 seconds after the transport fix. The public transfer check also falsely flagged a sound explanation, consistent with the concern in the authored-case results. The teacher dashboard uses saved analyses of 25 simulated responses. See the [evaluation report](nvidia-final-evaluation.md) for counts, failures, retry policy, and denominators.

## What's next
Use the independent labels to assess recognition of sound reasoning and unfamiliar errors, investigate the recorded false flags, and eventually study delayed transfer and classroom usefulness with consenting participants.
