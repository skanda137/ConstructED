"""
Core diagnosis pipeline for Misconception Radar.

Given a question + a student's free-text answer, this module:
1. Classifies the answer against a known misconception taxonomy — zero,
   one, or MORE THAN ONE misconception at once (compound misconceptions
   are real: a student can simultaneously believe impetus dissipates AND
   that heavier objects fall faster).
2. Generates a targeted Socratic follow-up question.
3. Supports a second turn: given the student's reply to the Socratic
   question, re-classifies their updated reasoning so the app can show a
   before/after confidence shift ("did the nudge work").

One path, one provider abstraction. Swap LLM providers by setting
LLM_PROVIDER=anthropic|openai. Only `_call_llm` needs to change for a new
provider.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

try:  # Streamlit imports this file directly; the API imports it as app.classifier.
    from .model_config import api_key as configured_api_key, runtime_settings
except ImportError:
    from model_config import api_key as configured_api_key, runtime_settings

DATA_DIR = Path(__file__).parent.parent / "data"


@dataclass
class MisconceptionHit:
    id: str
    name: str | None
    confidence: float  # 0-1, self-reported by the model


@dataclass
class Diagnosis:
    misconceptions: list[MisconceptionHit] = field(default_factory=list)
    is_correct: bool = False
    explanation: str = ""
    socratic_followup: str = ""
    raw_model_output: str = ""

    @property
    def misconception_ids(self) -> list[str]:
        return [m.id for m in self.misconceptions]


def load_misconceptions() -> dict:
    with open(DATA_DIR / "misconceptions.json", encoding="utf-8") as f:
        return json.load(f)


def load_questions() -> dict:
    with open(DATA_DIR / "questions.json", encoding="utf-8") as f:
        return json.load(f)


def _misconception_list_text(taxonomy: dict) -> str:
    return "\n".join(
        f"- {m['id']}: {m['name']} — {m['description']}"
        for m in taxonomy["misconceptions"]
    )


def _build_diagnosis_prompt(question_prompt: str, correct_answer: str, student_answer: str, taxonomy: dict) -> str:
    return f"""You are an expert physics tutor analyzing a student's conceptual
understanding, not just checking if their final answer is correct.

QUESTION POSED TO STUDENT:
{question_prompt}

CORRECT ANSWER / REASONING:
{correct_answer}

STUDENT'S ANSWER:
{student_answer}

KNOWN MISCONCEPTION TAXONOMY:
{_misconception_list_text(taxonomy)}

Task:
1. A student's answer can reflect ZERO, ONE, or MULTIPLE misconceptions at
   once. Identify every misconception id from the list above that the
   answer's reasoning reflects. Important: judge the REASONING, not just
   the final stated answer — a student can state the numerically/verbally
   correct final answer while reasoning through it incorrectly ("right
   answer, wrong reason"), and that still counts as reflecting a
   misconception.
2. If the reasoning reflects a misconception NOT in the list, use the id
   "novel" and describe it in the explanation.
3. If the reasoning is sound and matches the correct answer's logic, return
   an empty misconceptions list and set is_correct to true.
4. Write a one-to-two sentence explanation of the specific reasoning
   error(s) you detected (not a restatement of the correct answer).
5. Write ONE short Socratic follow-up question designed to make the student
   notice the flaw in their own reasoning, without stating the correct
   answer outright. If there are multiple misconceptions, target the most
   significant one.

Respond ONLY with valid JSON in this exact shape:
{{
  "misconceptions": [{{"id": "<id from list, or 'novel'>", "confidence": <float 0-1>}}],
  "is_correct": <true|false>,
  "explanation": "<one to two sentences>",
  "socratic_followup": "<one question, empty string if is_correct is true>"
}}
"""


def _build_followup_prompt(
    question_prompt: str,
    correct_answer: str,
    original_answer: str,
    socratic_question: str,
    student_reply: str,
    original_misconceptions: list[str],
    taxonomy: dict,
) -> str:
    return f"""You previously diagnosed a student's physics reasoning and asked
them a Socratic follow-up question. Now assess whether their reply shows
they've resolved the misconception(s), partially shifted, or are unchanged.

ORIGINAL QUESTION:
{question_prompt}

CORRECT ANSWER / REASONING:
{correct_answer}

STUDENT'S ORIGINAL ANSWER:
{original_answer}

MISCONCEPTIONS ORIGINALLY DETECTED: {", ".join(original_misconceptions) or "none"}

SOCRATIC FOLLOW-UP ASKED:
{socratic_question}

STUDENT'S REPLY TO THE FOLLOW-UP:
{student_reply}

KNOWN MISCONCEPTION TAXONOMY:
{_misconception_list_text(taxonomy)}

Task: re-diagnose the student's CURRENT understanding based on their reply,
using the same rules as before (reasoning over final answer, multiple
misconceptions allowed, "novel" for unrecognized errors, empty list +
is_correct=true if now sound).

Respond ONLY with valid JSON in this exact shape:
{{
  "misconceptions": [{{"id": "<id from list, or 'novel'>", "confidence": <float 0-1>}}],
  "is_correct": <true|false>,
  "explanation": "<one to two sentences on what changed, if anything>",
  "socratic_followup": "<a further nudge if still incorrect, empty string if is_correct is true>"
}}
"""


def _build_naive_baseline_prompt(question_prompt: str, correct_answer: str, student_answer: str) -> str:
    """No taxonomy given — just asked to spot the error in free text. This is
    the comparison point for eval.py: does the FCI-grounded taxonomy actually
    help, or would a generic prompt do just as well?"""
    return f"""QUESTION:
{question_prompt}

CORRECT ANSWER:
{correct_answer}

STUDENT'S ANSWER:
{student_answer}

Is the student's reasoning correct? If not, briefly name the conceptual
error in a few words, and write one follow-up question for the student.

Respond ONLY with valid JSON:
{{"is_correct": <true|false>, "error_label": "<short free-text label, or empty if correct>", "socratic_followup": "<question, or empty>"}}
"""


def _call_llm(prompt: str) -> str:
    settings = runtime_settings()
    provider = settings.provider
    api_key = configured_api_key(settings)

    if provider == "anthropic":
        import anthropic
        client = anthropic.Anthropic(api_key=api_key, timeout=settings.timeout_seconds, max_retries=0)
        resp = client.messages.create(
            model=settings.model,
            max_tokens=settings.max_output_tokens,
            temperature=settings.temperature,
            top_p=settings.top_p,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.content[0].text
    elif provider == "openai":
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url=settings.base_url,
                        timeout=settings.timeout_seconds, max_retries=0)
        resp = client.chat.completions.create(
            model=settings.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=settings.temperature,
            top_p=settings.top_p,
            max_tokens=settings.max_output_tokens,
        )
        return resp.choices[0].message.content
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")


def _strip_json_fence(raw: str) -> str:
    return raw[raw.find("{") : raw.rfind("}") + 1]


def _parse_diagnosis(raw: str, taxonomy: dict) -> Diagnosis:
    parsed = json.loads(_strip_json_fence(raw))
    name_by_id = {m["id"]: m["name"] for m in taxonomy["misconceptions"]}

    hits = []
    for item in parsed.get("misconceptions", []):
        mid = item.get("id")
        if mid != "novel" and mid not in name_by_id:
            raise ValueError(f"Unknown misconception id {mid!r} in LLM response: {raw}")
        hits.append(
            MisconceptionHit(
                id=mid,
                name=name_by_id.get(mid),  # None for "novel"
                confidence=float(item.get("confidence", 0.0)),
            )
        )

    diagnosis = Diagnosis(
        misconceptions=hits,
        is_correct=bool(parsed.get("is_correct", False)),
        explanation=parsed.get("explanation", ""),
        socratic_followup=parsed.get("socratic_followup", ""),
        raw_model_output=raw,
    )
    if diagnosis.is_correct and diagnosis.misconceptions:
        raise ValueError(f"Contradictory LLM response (is_correct with misconceptions): {raw}")
    return diagnosis


def diagnose(question_prompt: str, correct_answer: str, student_answer: str) -> Diagnosis:
    taxonomy = load_misconceptions()
    prompt = _build_diagnosis_prompt(question_prompt, correct_answer, student_answer, taxonomy)
    raw = _call_llm(prompt)
    return _parse_diagnosis(raw, taxonomy)


def diagnose_followup(
    question_prompt: str,
    correct_answer: str,
    original_answer: str,
    original_diagnosis: Diagnosis,
    student_reply: str,
) -> Diagnosis:
    """Second-turn re-classification after the student replies to the
    Socratic follow-up. Lets the UI show a before/after confidence shift."""
    taxonomy = load_misconceptions()
    prompt = _build_followup_prompt(
        question_prompt,
        correct_answer,
        original_answer,
        original_diagnosis.socratic_followup,
        student_reply,
        original_diagnosis.misconception_ids,
        taxonomy,
    )
    raw = _call_llm(prompt)
    return _parse_diagnosis(raw, taxonomy)


def naive_baseline_diagnose(question_prompt: str, correct_answer: str, student_answer: str) -> dict:
    """No taxonomy, no structured misconception ids — just a generic
    'is this right, what's wrong' prompt. Used only by eval.py to measure
    whether the FCI-grounded taxonomy actually earns its keep."""
    prompt = _build_naive_baseline_prompt(question_prompt, correct_answer, student_answer)
    raw = _call_llm(prompt)
    return json.loads(_strip_json_fence(raw))


if __name__ == "__main__":
    # Quick manual smoke test — requires LLM_API_KEY set in env.
    q = load_questions()["questions"][0]
    d = diagnose(
        question_prompt=q["prompt"],
        correct_answer=q["correct_answer"],
        student_answer="At the top the ball isn't moving so there's no acceleration on it.",
    )
    print(d)
