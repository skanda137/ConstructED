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
On 42 authored explanations the original NVIDIA classifier accepted three of ten sound answers, flagged four and returned three unusable results. After tuning, it accepted all ten. Novel-error recall rose from 0/6 to 3/6 with one false alarm. Only one of the six received exactly the intended label. Two had extra labels.

The cost was three wrongly accepted explanations among eight with a right answer for the wrong reason. The model accepted a lingering push, an imagined force needed for motion and an appeal to a law that retained an incompatible intuition. The previous version rejected all eight. We use the tool to guide discussion and would avoid automatic grading.

Across 38 cases usable in both versions, exact label matches increased from 20 to 23 and binary judgments from 34 to 35. These cases were used for tuning. Independent labels are pending.

The revised classifier produced 41 usable results in 47 requests, including five explicit retries. One compound case failed validation twice. The [comparison](reasoning-first.md) includes the additional twelve authored cases, the ambiguous circular-motion reference, and both versions' denominators. The dashboard uses saved analyses of 25 simulated classroom responses.

## What's next
Use the independent labels to assess recognition of sound reasoning and unfamiliar errors, investigate the recorded false flags, and eventually study delayed transfer and classroom usefulness with consenting participants.
