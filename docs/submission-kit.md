# Submission kit

Deadline: December 28, 11:45 PM CST, which is **December 29, 11:15 AM IST**. The write-up is the only required item. The repository, live link and video are optional but worth having.

## Pitch (20 seconds)

"A student can get a physics question right and still believe something false. Misconception Radar reads the explanation, finds the idea behind it, and quotes the student's own words as evidence. Then it asks the one question that helps them fix it themselves."

## Video (about 2 minutes 15 seconds)

Record real output. If a take gives a wrong diagnosis, record again, but do not edit the output.

| Time | On screen | Say |
|---|---|---|
| 0:00 | Rocket question, "Use an example" clicked | "This student says the rocket's velocity stays constant. That's correct. Full marks?" |
| 0:12 | Zoom to the second sentence of the answer | "Read on. They think motion needs a force. Right answer, wrong idea." |
| 0:25 | Click Analyze, diagnosis appears | "Misconception Radar separates the conclusion from the reasoning." |
| 0:40 | Highlighted quote | "It has to quote the student exactly. If the words aren't in the answer, the diagnosis is rejected." |
| 0:55 | Socratic question, type a corrected reply | "It asks a question and doesn't give the solution. The student does the work." |
| 1:15 | Fresh question, answer it | "Then a new situation, to check the idea and not the wording." |
| 1:30 | Type "Zero." on question 1 | "If there's no reasoning, it asks for some." |
| 1:38 | Teacher radar, filter one concept | "The teacher sees which idea to address, with an activity ready. These 25 responses are simulated." |
| 1:55 | Results table | "On 32 new cases we wrote, it caught all eight right answers with wrong reasons. On our earlier set, the same prompt missed three of eight. So it starts a discussion. It doesn't give a grade." |
| 2:08 | Title and link | "Misconception Radar. Find the wrong idea behind a right answer." |

Open the live site two minutes before recording, because the free host sleeps. Keep the finished video as the fallback if the site is down during judging.

## Screenshots

1. Rocket diagnosis with the quote highlighted (cover image)
2. Socratic question with a corrected reply
3. Fresh question passed
4. Teacher radar filtered to one concept, with the simulated-data notice visible
5. Phone layout of the diagnosis

## Questions judges may ask

**Why not ask ChatGPT?** You could, and on right versus wrong a generic prompt tied with us, 89.7% each on 39 cases. We add a named misconception, exact quoted evidence and a next step for the teacher.

**How accurate is it?** On cases we wrote ourselves, it gave exactly the right labels on 29 of 32 new ones and 26 of 42 older ones. We don't have independent accuracy yet, and the new cases may be easier.

**Does it improve learning?** We haven't tested that. The fresh question checks immediate transfer only.

**What is the worst failure?** Accepting a wrong reason because the answer is right: three of eight in our first set, none of eight in the second. In each miss the model restated the student's reason as correct physics and approved its own version. That is why the tool supports discussion and does not grade.

**You tuned on your own test. Why should we trust the numbers?** Treat them as development results. We published what got worse as well as what improved, and wrote the pass criteria for the next change before running it.

**What if the model quotes the student but misreads them?** That can happen. An exact quote proves the words are there, not that the reading is right. It lets a teacher check in seconds.

**Are those real students?** No. All 25 classroom responses are simulated and labeled that way.

**Why does the classroom data say Groq?** Those saved analyses came from an earlier model. Live diagnoses use NVIDIA Nemotron.

**What about student data?** Answers go to the model provider for analysis. Sessions stay in server memory for up to an hour, with no accounts or database. Don't enter names.

## Before submitting

- [ ] Patch merged, and the live site redeployed from that commit
- [ ] Rocket example gives the expected diagnosis on the live site, three tries in a row
- [ ] "Zero." asks for reasoning on the live site
- [x] [Evaluation plan](evaluation-plan.md) followed once; tuning stopped after run A
- [ ] Run A records saved in `data/`, so the published numbers can be checked
- [ ] Reviewer status is still true on the day you submit. The write-up says no one outside the team has confirmed the labels
- [ ] Both team members meet the students-only rule
- [ ] Video is public and its link works in a private window
- [ ] Repository is public and the README links work
- [ ] Submitted by December 28, IST, to leave a day of margin
