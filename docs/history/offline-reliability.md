# Offline reliability changes, December 22

These changes were made without a provider key. Run A later exercised them on 32 new cases. See the [result](../evaluation-plan.md).

## Garbled punctuation

All 11 non-ASCII character runs in the saved v8 explanations are garbled in the same way: UTF-8 text decoded as cp1252, so a dash becomes three characters. None is intact. All five v8 cases that failed validation (s7, p1, p5, r3, r4) contain an em dash, compared with 20 of 42 cases overall. A quote that spans a garbled dash can never match the student's text.

This is a likely cause, not a proven one. The harness did not save why outputs failed, and two contrast cases (b2, d2) failed with plain ASCII text. The garbling could also have happened when the records were exported.

**Run A did not confirm this.** It had two answers with dashes. One passed first time. The other, g08, failed for a different reason: the Socratic question was missing or not allowed. The decoding is harmless and stays, but it should not be described as the fix for failed outputs.

The app now decodes this pattern before validating. Quotes must still match exactly. The harness now saves `validation_reason` for contract failures, so later runs show the actual cause.

## Answers without reasoning

An answer made only of conclusion words ("Zero.", "9.8 m/s^2 downward") now gets a request for reasoning, with no model call. The rule looks at which words are present and not at length, so "Gravity still acts" goes to the model. It affects no case in the 42-case or 12-case sets. Vague answers such as "because of how the forces work" still depend on the model.

## Circular-motion reference

The q5 reference said tension and gravity both point toward the center. Gravity points down. The model was judging students against that text. `questions_v1.json` keeps the original and still matches both NVIDIA manifests. Results on q5 cases are not comparable across this change.

## New regression set

`data/regression_v2.json` has 32 cases: eight sound, eight with a right answer and wrong reasoning, and four each of single, compound, unfamiliar and ambiguous. It was drafted with AI assistance by someone who had read the v8 failures, so it is a development set. Five cases carry a `physics_review` note and still need a person's decision. The steps and the result are in the [evaluation plan](../evaluation-plan.md).

## Known and unchanged

- The prompt is unchanged. It refers to "the temperature error above", but no such example appears above. Fix it with the next measured prompt change.
- r1, r2 and r6 were accepted wrongly in v8 and have not been rerun.
