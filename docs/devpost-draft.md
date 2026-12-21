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
Development verification included a successful three-request NVIDIA learning flow on an authored mechanics case. The 12-request transport probe returned 12 responses, including one empty response, with no observed rate-limit errors or timeouts. The teacher dashboard uses saved Groq analyses of simulated responses. The final NVIDIA authored-case evaluation attempted all 84 taxonomy/baseline slots. 81 yielded usable results and 3 failed validation after the retry policy. Exact taxonomy label-set agreement on usable responses was 51.3% (39/42 coverage). On 39 paired usable cases, binary correctness was 89.7% for the taxonomy and 89.7% for the baseline. Independent reviewer labels are pending. See the [evaluation report](nvidia-final-evaluation.md) for details.

## What's next
Measure performance against both the authored dataset and independent labels, investigate errors, and eventually study delayed transfer and classroom usefulness with consenting participants.
