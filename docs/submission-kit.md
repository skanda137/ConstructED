# Submission kit

Deadline: December 28, 11:45 PM CST, which is **December 29, 11:15 AM IST**. The write-up is the only required item. The repository, live link and video are optional but worth having.

## Pitch (20 seconds)

"A student can get a physics question right and still believe something false. Misconception Radar reads the explanation, finds the idea behind it, and quotes the student's own words as evidence. Then it asks the one question that helps them fix it themselves."

## Video (2 minutes 25 seconds, maximum 2:30)

Record the screen directly at 1920x1080, not through a meeting. Hide webcams, bookmarks and the taskbar. Open the site two minutes early. Rehearse the run once. Cut waiting time, but never change a result.

| Time | On screen | Say |
|---|---|---|
| 0:00 | Top of the page. The card shows "They land together" and "Correct" | "Meera teaches physics. Tonight she has thirty answers to read. This one is correct, so it gets a tick." |
| 0:08 | Wipe slowly across the card | "But look at the reason. With no air, there's no gravity. That's wrong, and a grade will never show it." |
| 0:17 | Card fully revealed | "In a survey of sixty-five hundred students, traditional courses closed just 23 percent of the possible gain on tests of ideas like this." |
| 0:27 | Headline in view | "Misconception Radar finds the wrong idea behind a right answer." |
| 0:32 | Click "See it work" and wait for the diagnosis | "One click, live. It judges the reasoning apart from the answer, and highlights the student's exact words." |
| 0:46 | Socratic question. Paste the corrected reply | "It doesn't hand over the solution. It asks: with no gravity, would the balls fall at all? So the student fixes it." |
| 1:02 | Moon question. Paste the answer | "Now the same idea somewhere new. The Moon has no air, but it does have gravity." |
| 1:14 | Moon scene plays | "Both rocks land together. She has it." |
| 1:21 | Ball question, type "Zero." and submit | "What if there's no reasoning? Our code stops before the AI and asks why. Code also rejects any diagnosis that doesn't quote the student word for word." |
| 1:38 | Teacher radar. Click "Force & motion", then "Copy lesson plan" | "For Meera, that becomes a plan: which idea to teach, who holds it, and what to do tomorrow. This class is simulated." |
| 1:55 | "What's inside one answer" section, scrolling slowly | "Underneath is NVIDIA Nemotron. The rules it must pass are ours." |
| 2:04 | Results table in the write-up | "We ran eight right answers with wrong reasons three times each. It caught 21 of 24, and missed the same one every time. So it starts a conversation. It doesn't give a grade." |
| 2:19 | Back to the top of the page, card revealed | "Misconception Radar. Because right isn't the same as understood." |

Meera is an invented example. Say so in the video description. The survey figure is from Hake (1998) and is about teaching methods, not this tool.

Paste these exactly during the video. They passed on the live site on December 23:

- **Corrected reply:** "Gravity still acts without air. The bowling ball is pulled harder, but it is also harder to get moving, by exactly the same factor, so they land together."
- **Fresh Moon question:** "They land together. The Moon has gravity even though it has no air, and gravity gives every mass the same acceleration."

Aim for about -14 LUFS, with no silence longer than two seconds. Add captions and a description. Watch the published video once while logged out.

Keep the finished video as the fallback if the site is down during judging.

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

**Does it judge the second reply as well as the first?** We don't know yet. Our repeat tests cover first answers. In live checks it rejected one reasonable correction because it did not say the two effects cancel exactly. A more complete version was accepted five times out of five. A student who is wrongly rejected can reply again.

**What is the worst failure?** Accepting a wrong reason because the answer is right: three of eight in our first set, and 3 of 24 repeated checks in the second, all on the same answer. In each miss the model restated the student's reason as correct physics and approved its own version. That is why the tool supports discussion and does not grade.

**You tuned on your own test. Why should we trust the numbers?** Treat them as development results. We published what got worse as well as what improved, and wrote the pass criteria for the next change before running it.

**What if the model quotes the student but misreads them?** That can happen. An exact quote proves the words are there, not that the reading is right. It lets a teacher check in seconds.

**Are those real students?** No. All 25 classroom responses are simulated and labeled that way.

**Why does the classroom data say Groq?** Those saved analyses came from an earlier model. Live diagnoses use NVIDIA Nemotron.

**Did you choose an example that works?** Yes, for the video. The results table includes the cases that failed.

**What about student data?** Answers go to the model provider for analysis. Sessions stay in server memory for up to an hour, with no accounts or database. Don't enter names.

## How the entry meets the judging criteria

| Criterion | Weight | Where a judge sees it |
|---|---:|---|
| Educational problem | 30% | First screen: a correct answer with a wrong reason. Hake and FCI sources in the write-up |
| Creativity and originality | 25% | Finds errors inside right answers, and must quote the student's words |
| Quality of the prototype | 25% | One-tap live demo, full loop, teacher plan, phone and keyboard support |
| Evaluation and planning | 20% | Criteria written before the last test, repeated runs, failures published |

## Before submitting

- [x] Code merged and live at `d2e27b1`
- [x] Falling balls example is marked wrong as an unfamiliar error on the live site, five tries in a row
- [x] Corrected reply accepted five times out of five, and the Moon question passed, on the live site
- [x] "Zero." asks for reasoning on the live site
- [x] [Evaluation plan](evaluation-plan.md) followed; prompt tuning has ended
- [x] A3 and B3 records saved in `data/`, so the published numbers can be checked
- [ ] Reviewer status is still true on the day you submit. The write-up says no one outside the team has confirmed the labels
- [ ] Both team members meet the students-only rule
- [ ] "See it work" passes five times on the live site after the redesign is deployed
- [ ] A free uptime monitor opens `https://constructed.onrender.com/api/health` every 10 minutes until judging ends
- [ ] Fresh clone on another machine: README steps work
- [ ] Video is public, captioned, under 2:30, and its link works in a private window
- [ ] Submitted Devpost page opened and read on a phone
- [ ] Repository is public and the README links work
- [ ] Submitted by December 28, IST, to leave a day of margin
