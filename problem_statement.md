# Misconception Radar — Project Write-up (draft)

*Track: Machine Learning/AI Workflow. Thematic fit: "Understand and Diagnose."*

## The educational problem

Most feedback tools in education — autograders, multiple-choice quizzes,
even most AI tutors — answer one question: **is the student's answer
correct or incorrect?** They do not answer the more useful question:
**what specific, wrong mental model produced that answer?**

This matters because research on conceptual physics education (most
notably the Force Concept Inventory, Hestenes, Wells & Swackhamer, 1992)
has shown that students frequently arrive at wrong answers via a small,
well-documented set of recurring misconceptions — e.g., believing a
moving object carries a depleting "impetus," or that heavier objects fall
faster. These misconceptions are stable and resistant to correction by
generic "that's wrong, the right answer is X" feedback, because the
student's underlying mental model is never challenged — only their final
answer is.

A tutor who says "incorrect, acceleration is actually non-zero" teaches
the student a fact to memorize. A tutor who asks "if there's zero
acceleration at the top, why does the ball start moving downward a moment
later?" forces the student to confront the contradiction in their own
reasoning — which is how durable conceptual change actually happens.

## Our solution

**Misconception Radar** takes a student's free-text answer to a
conceptual question and:
1. Classifies it against a literature-grounded taxonomy of known
   misconceptions (not a guess — we started from documented FCI-style
   misconceptions, not invented categories).
2. Explains, in one sentence, the specific reasoning error detected.
3. Generates a Socratic follow-up question targeted at that exact
   misconception, rather than a generic "try again."

The MVP covers Newtonian mechanics (8 misconceptions, 8 seed questions),
chosen because it has the best-documented misconception research base of
any STEM subject — letting us ground the taxonomy in citations rather
than invent it, which we felt mattered more for a first version than
breadth across subjects.

## How it works (technical)

- A static, hand-curated misconception taxonomy (`data/misconceptions.json`)
  grounded in physics-education research.
- A single LLM call per diagnosis, prompted with the question, the correct
  reasoning, the taxonomy, and the student's answer — returns a
  structured classification + explanation + Socratic follow-up as JSON.
- A Streamlit front-end for live demos: pick a question, paste or type a
  student answer, see the diagnosis.

We deliberately did not train a custom classifier. With ~339 registrants
competing on a project-merit rubric (not a leaderboard), a correctly
scoped prompt-engineered pipeline that actually works end-to-end beats an
ambitious trained model that's unreliable by submission day.

## Evaluation and planning

**How we'd validate this for real use:**
- Collect a labeled set of real student answers (e.g., from an FCI
  administration) and measure classification precision/recall against
  human-labeled misconceptions, not just spot-check a handful of
  synthetic answers.
- A/B test the Socratic follow-up against a generic "incorrect, here's
  why" explanation on a small cohort, measuring whether students who got
  the Socratic version perform better on a follow-up question targeting
  the same misconception a week later (the actual claim we're making —
  durable conceptual change — needs a delayed-retention test, not just
  immediate accuracy).
- Track false-positive rate: wrongly diagnosing a correct-but-unusually-
  phrased answer as a misconception would erode student trust fast.

**Limitations (stated honestly, not hidden):**
- Covers one subject domain (mechanics) and 8 misconceptions — not a
  general-purpose system yet.
- Classification quality depends entirely on prompt quality and the
  underlying LLM's physics reasoning; we have not benchmarked this against
  a human expert rater.
- A "novel misconception" bucket exists but doesn't yet feed back into
  taxonomy growth — a real deployment would need a human-in-the-loop
  pipeline to curate new misconceptions over time.

**Future work:**
- Expand taxonomy to other subjects with strong misconception research
  (e.g., chemistry: particulate nature of matter; biology: evolution/
  natural selection misconceptions).
- Let teachers see aggregated misconception frequency across a class to
  target whole-class instruction, not just individual feedback.

## Why this fits ConstructEd's mission

This is explicitly about "developing deeper understanding" and "overcoming
learning barriers" — not accuracy-maximizing, but misconception-surfacing,
which is the stated gap the hackathon brief calls out directly.
