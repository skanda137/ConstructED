# Misconception Radar

*Find the wrong idea behind a right answer.*

## The problem

Ask a student what happens to a rocket after its engine shuts off in deep space. "It keeps a constant velocity" is correct, and most quizzes would stop there. Then the student explains: "Space has no friction. If there were any medium, a steady force would still be needed to keep it moving." The answer is right. The idea underneath, that motion needs a force, is one that Newton's first law was meant to replace.

A grade cannot show that difference, and a teacher with thirty written explanations rarely has time to look for it.

The problem is well documented. The Force Concept Inventory (Hestenes, Wells and Swackhamer, 1992) catalogs these beliefs. Hake's 1998 survey of 6,542 students in 62 introductory courses found that traditionally taught courses closed on average 23% of the possible gain on tests of this kind, compared with 48% for courses built around interactive engagement. Those figures describe teaching methods. They are not results from our tool.

## What it does

1. A student answers a conceptual question in their own words.
2. The app judges the reasoning separately from the conclusion. It names any of eight misconceptions mapped to Force Concept Inventory codes, or marks an unfamiliar error.
3. Every label must quote the student's exact words. If the quote is not in the answer, the diagnosis is rejected.
4. It asks one question aimed at the flaw, without giving the solution.
5. The student tries again. If the new reasoning holds, a fresh problem tests the same idea in a different setting.
6. If the student gives only an answer, such as "Zero.", the app asks for their reasoning and does not guess.

Teachers see which ideas recur across a class, the responses behind them, and a discussion question, activity and counterexample for each. The classroom shown is 25 simulated responses that we wrote, not real students.

## What makes it different

Automatic graders check the answer. Chat tutors usually explain the solution. We look for the belief that produced the answer, show the evidence for it, and hold back the solution so the student does the correcting.

## How we built it

React, TypeScript and Vite with a Remotion illustration, a FastAPI backend, and NVIDIA Nemotron for language. The model's output has to pass strict checks before anyone sees it: known labels only, exact quotes, and no contradiction between the verdict and the labels. We did not train a model. We used AI coding assistants, including OpenAI Codex and Claude, for code, tests and drafting.

## What we measured

We wrote 42 test explanations and ran them through the live model.

| | First version | After tuning |
|---|---:|---:|
| Usable outputs | 39 of 42 | 41 of 42 |
| Sound answers accepted | 3 of 7 | 10 of 10 |
| Wrong reasoning caught | 32 of 32 | 28 of 31 |
| Unfamiliar errors recognized | 0 of 6 | 3 of 6 |
| Exactly the right labels | 20 of 39 | 26 of 41 |

**The second column is not independent evidence.** We read the first version's mistakes and changed the prompt because of them, then ran the same cases again.

Tuning also cost us something. The first version told students with sound reasoning that they were wrong. The tuned one is fairer to them, but it accepted three of the eight explanations that reach the right answer for the wrong reason. That is the case we care about most. In all three, the model had restated the student's reason as correct physics and approved its own version. So we present the tool as a discussion aid and not a grader.

On the first version, a generic prompt with no misconception list matched our approach at judging right from wrong: 89.7% each on 39 shared cases. What our approach adds is the name of the idea, the quoted evidence and the next teaching step.

After that run we corrected one reference answer, added the check for answers without reasoning, and fixed a text-encoding fault. The table does not include those changes.

## What we learned

A high overall score can hide the failure that matters. Our first version scored 89.7% overall while rejecting most sound explanations, because most test cases were wrong answers. Breaking results down by type of reasoning changed what we worked on.

## What's next

- Labels from a reviewer outside the team, on cases we have not tuned against. *(Pending. Update or delete this line before submitting.)*
- A trial with consenting students that measures whether a corrected idea lasts beyond the session.
- More topics, each with its own documented misconceptions.

## Sources

- D. Hestenes, M. Wells, G. Swackhamer, "Force Concept Inventory," *The Physics Teacher* 30, 141 (1992).
- R. R. Hake, "Interactive-engagement versus traditional methods," *American Journal of Physics* 66, 64 (1998). doi:10.1119/1.18809
