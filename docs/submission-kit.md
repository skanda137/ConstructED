# Submission kit

Deadline: December 28, 11:45 PM CST, which is **December 29, 11:15 AM IST**. The write-up is the only required item. The repository, live link and video are optional but worth having.

## Pitch (20 seconds)

"A student can get a physics question right and still believe something false. Misconception Radar reads the explanation, finds the idea behind it, and quotes the student's own words as evidence. Then it asks the one question that helps them fix it themselves."

## Video (about 2 minutes 15 seconds)

Record real output. If a take gives a wrong diagnosis, record again, but do not edit the output.

| Time | On screen | Say |
|---|---|---|
| 0:00 | Falling balls question (selected when the page opens), "Use an example" clicked | "A bowling ball and a tennis ball, no air resistance. This student says they land together. That's correct. Full marks?" |
| 0:12 | Zoom to "with no air there is no gravity" | "Read the reason. They think no air means no gravity. Then nothing would fall at all. Right answer, wrong idea." |
| 0:25 | Click Analyze, diagnosis appears | "Misconception Radar separates the conclusion from the reasoning. This error isn't on its list of eight, so it says so. It doesn't force a label." |
| 0:40 | Highlighted quote | "It has to quote the student exactly. If the words aren't in the answer, the diagnosis is rejected." |
| 0:55 | Socratic question, type a corrected reply | "It asks a question and doesn't give the solution. The student does the work." |
| 1:15 | Fresh question, answer it | "Then a new situation: two rocks on the Moon. No air, but there is gravity. That tests the exact idea they got wrong." |
| 1:30 | Switch to the ball question and type "Zero." | "If there's no reasoning, it asks for some." |
| 1:38 | Teacher radar, filter one concept | "The teacher sees which idea to address, with an activity ready. These 25 responses are simulated." |
| 1:55 | Results table | "We ran eight right answers with wrong reasons three times each. It caught 21 of 24, and missed the same one every time. So it starts a discussion. It doesn't give a grade." |
| 2:08 | Title and link | "Misconception Radar. Find the wrong idea behind a right answer." |

Type these during the video:

- **Corrected reply:** "Gravity still pulls on both balls without air. The heavier ball is pulled harder, but it also takes more force to speed up, so both fall at the same rate."
- **Fresh Moon question:** "They land together. The Moon has gravity even though it has no air, and gravity gives every mass the same acceleration."

Open the live site two minutes before recording, because the free host sleeps. Keep the finished video as the fallback if the site is down during judging.

## Screenshots

1. Falling balls diagnosis with the quote highlighted (cover image)
2. Socratic question with a corrected reply
3. Fresh question passed
4. Teacher radar filtered to one concept, with the simulated-data notice visible
5. Phone layout of the diagnosis

## Questions judges may ask

**Why not ask ChatGPT?** You could, and on right versus wrong a generic prompt tied with us, 89.7% each on 39 cases. We add a named misconception, exact quoted evidence and a next step for the teacher.

**How accurate is it?** On cases we wrote ourselves, it caught 21 of 24 right answers with wrong reasons and accepted 24 of 24 sound ones, over three runs of 16 new cases. Exact labels were 29 of 32 on one run of the full new set and 26 of 42 on the older set. We don't have independent accuracy yet, and the new cases may be easier.

**Does it improve learning?** We haven't tested that. The fresh question checks immediate transfer only.

**Does it ever fail to answer?** Sometimes. About 1 in 20 first outputs fail our checks (4 of 79). The app asks the model once more, records it in the server log, and shows an error if that fails too. Our test results count first tries separately.

**What is the worst failure?** Accepting a wrong reason because the answer is right: three of eight in our first set, and 3 of 24 repeated checks in the second, all on the same answer. In each miss the model restated the student's reason as correct physics and approved its own version. That is why the tool supports discussion and does not grade.

**You tuned on your own test. Why should we trust the numbers?** Treat them as development results. We published what got worse as well as what improved, and wrote the pass criteria for the next change before running it.

**What if the model quotes the student but misreads them?** That can happen. An exact quote proves the words are there, not that the reading is right. It lets a teacher check in seconds.

**Are those real students?** No. All 25 classroom responses are simulated and labeled that way.

**Why does the classroom data say Groq?** Those saved analyses came from an earlier model. Live diagnoses use NVIDIA Nemotron.

**Did you choose an example that works?** Yes, for the video. The results table includes the cases that failed.

**What about student data?** Answers go to the model provider for analysis. Sessions stay in server memory for up to an hour, with no accounts or database. Don't enter names.

## Before submitting

- [ ] Patch merged, and the live site redeployed from that commit
- [ ] Falling balls example is marked wrong as an unfamiliar error on the live site, five tries in a row
- [ ] "Zero." asks for reasoning on the live site
- [x] [Evaluation plan](evaluation-plan.md) followed; prompt tuning has ended
- [ ] A3 and B3 records saved in `data/`, so the published numbers can be checked
- [ ] Reviewer status is still true on the day you submit. The write-up says no one outside the team has confirmed the labels
- [ ] Both team members meet the students-only rule
- [ ] Video is public and its link works in a private window
- [ ] Repository is public and the README links work
- [ ] Submitted by December 28, IST, to leave a day of margin
