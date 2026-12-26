# Misconception Radar: final report

This is the single account of the project. Older working notes are in [history](history/README.md).

## The problem

Drop a bowling ball and a tennis ball together, ignoring air resistance. Which lands first? A student answers: "They land together." Correct, and most quizzes would stop there. Then the student explains: "With no air there is no gravity, so weight stops mattering." The answer is right. The reason is not. Without gravity, neither ball would fall.

Picture a teacher with thirty of these to read tonight. The answer is right, so it gets a tick and the wrong idea goes to the next class. A grade cannot show the difference.

The problem is well documented. The Force Concept Inventory (Hestenes, Wells and Swackhamer, 1992) catalogs these beliefs. Hake's 1998 survey of 6,542 students in 62 introductory courses found that traditionally taught courses closed on average 23% of the possible gain on tests of this kind, compared with 48% for courses built around interactive engagement. Those figures describe teaching methods. They are not results from our tool.

## What it does

1. A student answers a conceptual question in their own words.
2. The app judges the reasoning separately from the conclusion. It names any of eight misconceptions mapped to Force Concept Inventory codes, or marks an unfamiliar error.
3. Every label must quote the student's exact words. If the quote is not in the answer, the diagnosis is rejected.
4. It asks one question aimed at the flaw, without giving the solution.
5. The student tries again. If the new reasoning holds, a fresh problem tests the same concept in a different setting.
6. If the student gives only an answer, such as "Zero.", the app asks for their reasoning and does not guess.

Teachers see which ideas recur across a class, what each student wrote, and a discussion question, activity and counterexample for each, ready to copy into a lesson plan. The classroom shown is 25 simulated responses that we wrote, not real students.

## Architecture

1. The React page sends the question ID and the student's text to the FastAPI server.
2. Code checks for reasoning. An answer such as "Zero." gets a request for reasoning, with no model call.
3. NVIDIA Nemotron returns a structured diagnosis.
4. Code rejects it unless every label is known, every quote matches the current text exactly, and the verdict agrees with the labels. It retries once, logs the reason, and then shows an error.
5. A corrected reply that is judged sound unlocks a fresh question on the same concept.

Keys stay on the server. Sessions stay in memory for up to an hour, with no accounts or database.

## What we measured

We wrote two sets of test explanations and ran them through the live model. Failed outputs count as misses.

| | First version, 42 cases | Current prompt, same 42 | Current prompt, 32 new |
|---|---:|---:|---:|
| Sound answers accepted | 3/10 | 10/10 | 24/24 (8 cases, 3 runs) |
| Right answer, wrong reason: caught | 8/8 | 5/8 | 21/24 (8 cases, 3 runs) |
| Unfamiliar errors recognized | 0/6 | 3/6 | 8/9 |
| Vague answers: asked for reasoning | not tested | not tested | 3/4 |
| Exactly the right labels | 20/42 | 26/42 | 29/32 |

**These are development results, not independent accuracy.** We changed the prompt after reading the first version's mistakes, then ran the same 42 cases again. The 32 new cases were written and frozen before they were run, and we did not tune on them. But they were drafted with AI help by someone who knew the earlier failures, and no one outside the team has confirmed the labels. They may simply be easier.

Tuning made the tool fairer to students with sound reasoning, but it began to accept some wrong reasons. In the older set it missed three of eight. In the new set it missed one of eight, and it missed that one all three times: a student who said the throw's force had been "used up". In these misses the model restated the student's reason as correct physics and approved its own version. That is why we present the tool as a discussion aid, not a grader.

Repeating the runs changed our conclusion. Our first pass over the new set caught all eight, and we wrote that up in our repository. A later try on one of the same answers failed, so we ran those cases three more times. The other rows in the last column come from a single run.

One of the eight wrong-reason cases in the older set is disputed: part of what that student says is defensible physics. Without it, the first two columns read 7/7 and 4/7.

In the new set, one vague answer was accepted as sound and two answers got wrong or extra labels. In that single run, two outputs failed our checks and passed on one recorded retry. The new set has no case for one of the eight misconceptions, the belief that only active agents exert force.

These results cover first answers only. We have not measured how well the app judges a student's second reply. In live checks it rejected one reasonable correction because it left out a step, and accepted a more complete version five times out of five.

On the first version, a generic prompt with no misconception list matched ours at judging right from wrong: 89.7% each on 39 shared cases. What our approach adds is the name of the idea, the quoted evidence and the next teaching step.

## What we learned

One clean run is not proof. A perfect score on eight cases fell apart when we repeated it, so we now repeat before we report.

We wrote pass criteria before testing our last prompt change. It failed them badly: 53 of 54 attempts returned output we could not read. We dropped it and kept the earlier prompt.

A high overall score can hide the failure that matters. Our first version scored 89.7% overall while rejecting most sound explanations, because most test cases were wrong answers. Breaking results down by type of reasoning changed what we worked on.

## Known limits

- It accepts some wrong reasons when the answer is right, such as a throw's force being "used up".
- Replies to follow-up questions have not been measured.
- One simulated classroom response, S11, looks sound but was marked wrong by the earlier Groq model. We left it in and say so on the page.
- We have not tested whether students learn more.

## Evidence

- [Evaluation plan, criteria and results](evaluation-plan.md)
- `data/repeat_v1_a3_records.json` and `data/regression_v2_run_a_records.json`: saved model outputs behind the table
- `python -m scripts.summarize_run data/repeat_v1_a3_records.json --cases data/repeat_v1.json` reprints the counts without a model call

## Sources

- D. Hestenes, M. Wells, G. Swackhamer, "Force Concept Inventory," *The Physics Teacher* 30, 141 (1992).
- R. R. Hake, "Interactive-engagement versus traditional methods," *American Journal of Physics* 66, 64 (1998). doi:10.1119/1.18809
