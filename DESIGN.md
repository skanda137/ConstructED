---
name: Misconception Radar
description: A physics reasoning workbench
colors:
  graphite: "#101210"
  moss-panel: "#191c18"
  moss-raised: "#20251e"
  border: "#30362b"
  ivory: "#f0f2e9"
  muted: "#a7aea2"
  dim: "#929b8a"
  lime: "#ccf481"
  amber: "#e9bc77"
typography:
  body:
    fontFamily: "Figtree Variable, sans-serif"
    fontWeight: 420
  display:
    fontFamily: "Figtree Variable, sans-serif"
    fontSize: "clamp(32px,3.05vw,51px)"
    fontWeight: 510
    lineHeight: 1.04
    letterSpacing: "-.04em"
rounded:
  panel: "11px"
  control: "6px"
  textarea: "7px"
spacing:
  panel-gap: "21px"
components:
  button-primary:
    backgroundColor: "{colors.lime}"
    textColor: "#202918"
    rounded: "{rounded.control}"
    padding: "13px 18px"
  button-secondary:
    backgroundColor: "#283221"
    textColor: "#d7e8c3"
    rounded: "{rounded.control}"
    padding: "11px 14px"
---
# Design System: Misconception Radar

## Overview
**Creative North Star: "The Physics Reasoning Workbench"**
A physics reasoning workbench pairs the student’s explanation with a diagnosis and a targeted next question. Graphite surfaces, moss layering and restrained lime accents keep the answer central; a bounded radar field provides the signature graphic.

**Key Characteristics:**
- Compact working surfaces
- Inline answer and evidence pairing
- Bounded radar motion

## Colors
Graphite and moss form a quiet instrument surface; lime marks actions and sound reasoning, amber marks ideas to revisit.
- **Primary:** Lime for the primary action, active navigation and chart marks.
- **Neutral:** Graphite canvas, moss panels and raised controls, ivory text, muted and dim supporting text, border separators.
- **Secondary:** Amber for revisit verdicts and model-confidence values; always pair color with text.

## Typography
Figtree Variable supplies the application text, with sans-serif fallback. The procedural radar scene uses sans-serif labels.
- Display: 510 weight, responsive 32–51px, 1.04 line height and -.04em tracking; wide-screen overrides reach 52px.
- Page headline: 44px, 510 weight, 1.08 line height; 37px at narrower widths.
- Section title: 15px, 550 weight; workflow heading 19px, 530 weight.
- Answer body: 13px, 1.65 line height; question copy 15px, 1.55 line height.
- Compact labels: generally 10–12px; numeric counts use tabular numerals.

## Layout
The fixed desktop sidebar is 224px wide, the topbar 77px tall, and main content has 37px horizontal padding with a 1640px maximum width. Answer and diagnosis use a 1fr/.94fr grid with a 21px gap. At 1150px the sidebar narrows to 194px; at 950px panels stack. At 650px navigation becomes a drawer, main padding becomes 16px, and the analyze CTA stays in normal document flow below its answer. At 1900px the sidebar grows to 240px. Teacher tables scroll inside their container (650px minimum table width).

## Elevation & Depth
Panels use tonal layering and 1px borders rather than general card shadows.
**Shadow Vocabulary:** selected mode `0 1px 3px #0003`; help dialog `0 22px 70px #0006`. The modal backdrop uses `#080d09c4` and 5px blur.

## Shapes
Panels use 11px corners, compact controls 6px, textareas 7px, and the radar introduction 12px. Phone panels and introduction use 9px. Circular steps, status dots and radar rings supply instrument cues.

## Components
- **Primary button:** lime, 13px/610 text, 13px 18px padding; hover #ddffa3. Disabled background #344228, border #3e5030, text #abbc97. Analyze fills its panel and has a 46px minimum height.
- **Secondary button:** moss, 11px 14px padding; hover #303f25 with #94b274 border. Disabled controls retain the shared .45 opacity.
- **Inputs:** visible labels, moss-dark textarea #13180f, 14px 15px padding and #414a39 border. Focus turns the border lime with a subtle ring; character count and hint sit beneath.
- **Navigation:** 7px rounded rows, 13px 12px padding; hover #20261b, selected #27311f with lime text. Mobile drawer uses an overlay and explicit menu control.
- **Diagnosis:** distinguish waiting, busy, error and returned results. Verdict, named concepts, explanation and follow-up appear in sequence. Confidence is explicitly a model estimate; the next-reply check does not establish lasting learning.
- **Teacher radar and records:** calculate counts from the filtered saved simulated responses. One response may occupy multiple axes. Preserve the simulated-data notice, table filters and empty states.
- **Particle radar:** a canvas of dots behind the introduction. Dots scatter from the cursor and spring back. It is decoration, not data. It pauses off screen.
- **Answer X-ray:** wiping across a marked answer reveals the reasoning. It is a range input, so it also works by touch and keyboard.
- **Moon landing:** appears only after a sound answer to the Moon question, because it gives the answer away.
- **Exploded diagnosis:** four layers separate as the section scrolls into view.
- **Reduced motion:** every effect shows its finished state and nothing moves. Smallest text is 12px.
- **Focus:** buttons and links receive a 2px lime outline with 4px offset. Preserve input focus borders and the skip link.

## Do's and Don'ts
### Do:
- **Do** keep answer and feedback adjacent on desktop and sequential on phones.
- **Do** label teacher records as saved simulated data and confidence as an uncalibrated model estimate.
- **Do** retain keyboard focus, pause and reduced-motion behavior.
### Don't:
- **Don’t** fabricate accuracy, classroom records or learning-benefit claims.
- **Don’t** turn the compact radar introduction into a marketing hero.
