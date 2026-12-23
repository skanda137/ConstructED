# Evaluation plan: judge the reason as written

## Final result, December 23: candidate rejected, current prompt kept

| Planned 48 | A3, current prompt | B3, candidate |
|---|---:|---:|
| Sound answers accepted | 24/24 | 1/24 |
| Wrong reasons caught | 21/24 | 0/24 |
| Exact labels | 41/48 | 1/48 |
| Usable outputs | 48/48 | 1/48 |
| Attempts | 50 | 54 |

B3 failed every criterion, so C1 and C2 were not run. It reached its request limit with 27 cases failed and 20 never tried.

- **What B3 shows.** 53 of its 54 attempts were not valid JSON. The likely cause is the new instruction to copy the student's reason "in single quotes", which invites single-quoted JSON values. Raw outputs were not saved, so this is not confirmed. B3 shows that this wording cannot ship. It does not show whether judging the reason as written would help.
- **What A3 shows.** All three misses are the same case, g17 ("the upward force the hand put into the ball has been used up"). The other seven wrong-reason cases were caught in 3/3 repeats. The single run A result for g17 was the exception.
- **Extra labels.** g32 was caught every time but always got a second label. g31 got a known label once in place of "unfamiliar".
- **Prompt work ends here,** as the amendment below says.

**Demo example: g20** ("with no air there is no gravity"). It was labeled exactly right in run A and in all three A3 repeats. This departs from the amendment, which asked for a known label. The app offered no fresh question after an unfamiliar error, and now it offers the one for the question's own concept. g17 failed 3/3 and g32 carried an extra label, so neither is used.

## Amendment, December 22, late evening: repeat runs

**Why the plan was reopened.** Run A caught g17 (the ball whose throwing force is "used up"). Hours later, the same sentence and the same prompt were tried once as a demo and the model accepted it as sound. Its explanation said gravity acts "after the hand's influence is spent", which is the rewriting seen in r1, r2 and r6. One pass over each case was not enough to say the problem was absent, so the 8/8 that triggered the stopping rule is not reliable.

This amendment was written after seeing that failure and before any repeat run. The candidate prompt is the one written before run A, unchanged.

**Method.** `data/repeat_v1.json` runs the eight sound and eight wrong-reason cases three times each: 24 verdicts per group. Repeats of one case are not independent cases.

| Run | Prompt | Verdicts | Request limit |
|---|---|---:|---:|
| A3 | Current | 48 | 54 |
| B3 | Candidate | 48 | 54 |
| C1, only if B3 passes | Candidate, 32 newer cases | 32 | 36 |
| C2, only if B3 passes | Candidate, 42 original cases | 42 | 46 |

At most 190 requests. One recorded retry per failed output. Stop on a quota, timeout or connection error.

**B3 passes only if all of these hold.** Failed outputs count as misses.

1. Wrong reasons caught: at least 22/24, and at least three more than A3.
2. Sound answers accepted: at least 22/24, and at most one fewer than A3.
3. Usable outputs: at most two fewer than A3.

**Then C1 and C2 must keep:** at least 27/32 exact labels and 3/4 vague answers sent back for reasoning on the newer cases, and at least 9/10 sound answers accepted and 26/42 exact labels on the original cases.

If any check fails, keep the current prompt. Either way this is the last prompt experiment before submission, and all runs are reported, including the single failed demo attempt.

**Demo example.** Use one with a known label that is right in 3/3 repeats under the prompt that ships, then 5/5 more in the browser. g32 is preferred. g30 is not: in a rotating frame an outward force is a legitimate description, so a physicist could defend the student.

---

## Result, December 22: stopped after run A

Run A used the current prompt on the 32 new cases, at commit 3ada0ff. It caught 8/8 right answers with wrong reasoning, so the plan's stopping rule applied. The candidate prompt was not applied, and runs B and C were not made.

| Run A | Planned | First try | Usable | Right verdict | Exact labels |
|---|---:|---:|---:|---:|---:|
| Sound | 8 | 8 | 8 | 8 | 8 |
| Single | 4 | 3 | 4 | 4 | 4 |
| Compound | 4 | 4 | 4 | 4 | 4 |
| Unfamiliar | 4 | 4 | 4 | 4 | 3 |
| Right answer, wrong reasoning | 8 | 7 | 8 | 8 | 7 |
| Ambiguous | 4 | 4 | 4 | 3 | 3 |
| All | 32 | 30 | 32 | 31 | 29 |

- **Attempts:** 34 recorded. One of them, g21, was answered by the no-reasoning check without a model call.
- **Misses:** g16 (expected an unfamiliar error, got two known labels), g24 (a vague answer accepted as sound), g32 (an extra unfamiliar label).
- **Failed first tries:** g08 (Socratic question missing or not allowed) and g18 (invalid JSON). Both passed on their one retry.
- **Unfamiliar errors:** precision 8/9, recall 8/9.
- **Macro F1:** 83.3%. Do not lead with this figure. The set has no case for `only_active_agents_exert_force`, so one wrong use of that label scores the class zero. That gap is a flaw in how the set was written.
- **Labels:** the five flagged labels were kept after a provisional review by an AI assistant, not a person. Two of the three misses (g16, g32) are among them.

**How to read it.** The same prompt caught 5/8 of these cases in the original set and 8/8 here. The prompt did not improve between the two. The new cases may be easier, or results may vary between runs. The weakness seen in r1, r2 and r6 has not been shown to be fixed.

Everything below is the plan as written before the run.

Written December 22, before any model run on `data/regression_v2.json`. Do not change the criteria after seeing results.

## What the saved results show

Counts are out of all planned cases. A failed output counts as a miss.

| 42 original cases | First NVIDIA version | v8 (live now) |
|---|---:|---:|
| Sound answers accepted | 3/10 | 10/10 |
| Right answer, wrong reasoning: caught | 8/8 | 5/8 |
| Exact labels, single misconception | 11/12 | 8/12 |
| Exact labels, all | 20/42 | 26/42 |
| Usable on the first try | 33/42 | 37/42 |

**Wrong reasons accepted (r1, r2, r6).** In all three, the model's explanation rewrites the student's reason as correct physics and then approves the rewrite. For r2 it says the push and friction balance. The student never mentioned friction. They said the push matches what the box "needs" to keep moving.

**Unfamiliar errors (r5, r8, n2, n3, n4).** The verdict was right every time: all five were rejected. The problem is the label. The model adds or substitutes the nearest known one. Some of these labels are debatable. In r5 a table "senses" weight and "decides" to push, which is close to the known belief that only active agents exert force.

**Extra labels.** "Motion implies force" was added or substituted wrongly in four cases (s6, e2, e4, n2).

**False flags.** None on sound answers in v8. In an earlier live check of the first version, a sound answer to a fresh question was flagged.

## The one change

Ask the model to copy the student's reason and judge it as written. Nothing else in the prompt changes:

> Begin it by copying the student's stated reason word for word in single quotes. Judge that reason exactly as written and do not restate it as correct physics. If it becomes true only when you add, remove or replace a cause, choose ERROR even when the conclusion is right. Leaving out a detail is not a wrong cause.

This targets the shared cause of the three acceptances, which matter most to the project. It contains no wording from a test case. The main risk is flagging sound answers again, so that is a hard limit below.

## Budget: 124 requests at most

| Run | Prompt | Cases | Limit |
|---|---|---:|---:|
| A | Current | 32 new | 38 |
| B | Candidate | 32 new | 38 |
| C, only if B passes | Candidate | 42 original | 48 |

One run each, with at most one recorded retry for a failed output. The evaluator counts a case as an attempt even when the no-reasoning check answers it without a model call. If the provider returns a quota error, stop. Do not switch models.

## Pass or fail

B must meet all of these. Counts are out of planned cases.

1. Right answer, wrong reasoning: at least 7/8 caught, and at least one more than A.
2. Sound answers: at least 7/8 accepted, and no fewer than A.
3. Exact labels overall: no fewer than A.
4. Usable outputs: no fewer than A minus one.

Then C must keep at least 9/10 sound answers accepted and at least 26/42 exact labels. C checks for regressions. A gain there is not evidence, because this change was designed from those cases.

If A already catches 8/8, there is nothing to fix. Keep the current prompt.

If any criterion fails, keep the current prompt and stop tuning. Report both runs either way.

With eight cases per group, one case moves a rate by 12.5 points. A pass justifies choosing the candidate. It does not establish accuracy.

## Labels that need a physics reviewer

New cases, before run A:

- **g11:** two beliefs, or one described twice?
- **g14:** unfamiliar error, or motion needs a force?
- **g16:** unfamiliar error, or a fixed support force?
- **g19:** unfamiliar error, or only active agents exert force?
- **g32:** impetus alone, or motion needs a force as well?

These five can change exact-label scores. They do not affect criteria 1 and 2, because every version of the label still means "wrong reasoning".

Original cases, for the record only (do not edit them):

- **r3:** says a force would be needed to keep a rocket at constant speed in a medium. With drag, that is true. The label may be wrong, so flagging it may be a false flag. All versions flagged it. Without r3, wrong reasons caught are 7/7 for the first version and 4/7 for v8. It was briefly the demo example and has been replaced.
- **c5:** says gravity points toward the center. Should it count as sound?
- **r5:** the same question as g19.
- **n4:** a destroyed car exerts no force. Unfamiliar error, or obstacles exert no force?
