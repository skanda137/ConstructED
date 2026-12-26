"""Local dashboard API. Provider keys and reference reasoning stay on the server."""
import json
import logging
import secrets
import threading
import time
from dataclasses import asdict
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, model_validator
from openai import APITimeoutError as OpenAITimeoutError
from anthropic import APITimeoutError as AnthropicTimeoutError

from app.classifier import DiagnosisValidationError, diagnose, diagnose_followup, load_misconceptions, load_questions
from app.model_config import api_key as configured_api_key, runtime_settings

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DIST = ROOT / "dashboard/dist"
app = FastAPI(title="Misconception Radar", docs_url=None, redoc_url=None)
sessions = {}
session_lock = threading.Lock()
capacity = threading.BoundedSemaphore(2)


class AnswerRequest(BaseModel):
    question_id: str | None = None
    question: str = Field(default="", max_length=3000)
    reference: str = Field(default="", max_length=5000)
    answer: str = Field(min_length=1, max_length=12000)

    @model_validator(mode="after")
    def complete(self):
        if not self.answer.strip():
            raise ValueError("Write an answer first.")
        if not self.question_id and (not self.question.strip() or not self.reference.strip()):
            raise ValueError("Custom questions need a question and reference reasoning.")
        return self


class ReplyRequest(BaseModel):
    session_id: str = Field(min_length=10, max_length=100)
    reply: str = Field(min_length=1, max_length=12000)


class TransferRequest(ReplyRequest):
    question_id: str = Field(min_length=1, max_length=20)


def transfer_question(diagnosis, original_prompt):
    questions = json.loads((DATA / "transfer_questions.json").read_text(encoding="utf-8"))["questions"]
    by_concept = {q["misconception_id"]: q for q in questions}
    for hit in sorted(diagnosis.misconceptions, key=lambda hit: -hit.confidence):
        question = by_concept.get(hit.id)
        if question and question["prompt"] != original_prompt:
            return question
    if diagnosis.misconceptions:
        # Unfamiliar errors have no bank entry, so test the concept the seed question is about.
        seed = next((q for q in load_questions()["questions"] if q["prompt"] == original_prompt), None)
        if seed:
            return by_concept[seed["likely_misconceptions"][0]]
    return None


logger = logging.getLogger("uvicorn.error")
INVALID_OUTPUT = (ValueError, TypeError, KeyError, AttributeError)


def invalid_reason(error):
    # Contract messages are fixed text. Anything else is logged by type only.
    return str(error) if isinstance(error, DiagnosisValidationError) else type(error).__name__


def model_call(function, *args):
    try:
        configured_api_key(runtime_settings())
    except RuntimeError:
        raise HTTPException(503, "Connect a model API key on the server to analyze answers.")
    if not capacity.acquire(blocking=False):
        raise HTTPException(429, "Two analyses are already running. Please try again shortly.")
    try:
        try:
            return function(*args)
        except INVALID_OUTPUT as error:
            # The model broke the output contract. Ask once more; a second failure is shown to the user.
            logger.warning("Invalid model output, retrying once: %s", invalid_reason(error))
            return function(*args)
    except Exception as error:
        if isinstance(error, INVALID_OUTPUT):
            logger.error("Invalid model output: %s", invalid_reason(error))
        if isinstance(error, (TimeoutError, OpenAITimeoutError, AnthropicTimeoutError)):
            raise HTTPException(504, "The AI provider timed out. Your answer is preserved; please try again.") from None
        if getattr(error, "status_code", None) == 429:
            raise HTTPException(429, "The AI provider's request allowance is temporarily exhausted. Wait for quota to replenish, then try again.") from None
        if getattr(error, "status_code", None) in (401, 403):
            raise HTTPException(503, "The AI provider did not accept the server's key or model access. Check provider settings.") from None
        if isinstance(error, INVALID_OUTPUT):
            raise HTTPException(502, "The model returned an incomplete diagnosis. Please try again.") from None
        raise HTTPException(503, "The AI provider could not finish this analysis. Check the connection and try again.") from None
    finally:
        capacity.release()


def load_classroom():
    """Saved analyses joined with what each simulated student wrote."""
    path = DATA / "classroom_results.json"
    if not path.exists():
        return None
    results = json.loads(path.read_text(encoding="utf-8"))
    batch = json.loads((DATA / "classroom_batch.json").read_text(encoding="utf-8"))["responses"]
    answers = {row["student_id"]: row["answer"] for row in batch}
    for row in results["per_student"]:
        row["answer"] = answers[row["student_id"]]
    return results


@app.get("/api/bootstrap")
def bootstrap():
    settings = runtime_settings()
    try:
        configured_api_key(settings)
        ready = True
    except RuntimeError:
        ready = False
    taxonomy = load_misconceptions()
    return {
        "ready": ready,
        "provider": settings.service,
        "model": settings.model,
        "model_configuration": settings.public_metadata(),
        "questions": [{"id": q["id"], "prompt": q["prompt"]} for q in load_questions()["questions"]],
        "taxonomy": taxonomy["misconceptions"],
        "classroom": load_classroom(),
    }


@app.post("/api/diagnose")
def analyze(body: AnswerRequest):
    if body.question_id:
        question = next((q for q in load_questions()["questions"] if q["id"] == body.question_id), None)
        if not question:
            raise HTTPException(422, "Choose a question from the question bank.")
        prompt, reference = question["prompt"], question["correct_answer"]
    else:
        prompt, reference = body.question.strip(), body.reference.strip()
    diagnosis = model_call(diagnose, prompt, reference, body.answer.strip())
    session_id = secrets.token_urlsafe(24)
    with session_lock:
        expired = [sid for sid, state in sessions.items() if time.monotonic() - state[0] > 3600]
        for sid in expired:
            sessions.pop(sid, None)
        while len(sessions) >= 256:
            sessions.pop(next(iter(sessions)))
        sessions[session_id] = (time.monotonic(), prompt, reference, body.answer.strip(), diagnosis, transfer_question(diagnosis, prompt), None)
    result = asdict(diagnosis)
    result.pop("raw_model_output", None)
    return {"session_id": session_id, "diagnosis": result}


@app.post("/api/followup")
def followup(body: ReplyRequest):
    if not body.reply.strip():
        raise HTTPException(422, "Write your reply first.")
    with session_lock:
        state = sessions.get(body.session_id)
    if state is None or time.monotonic() - state[0] > 3600:
        raise HTTPException(410, "This diagnosis session expired. Analyze the original answer again.")
    _, prompt, reference, original, diagnosis, target, _ = state
    # Rechecking the original reply revokes its previous transfer offer.
    with session_lock:
        if sessions.get(body.session_id) is not state:
            raise HTTPException(409, "The session changed. Try again.")
        state = (*state[:6], None)
        sessions[body.session_id] = state
    updated = model_call(diagnose_followup, prompt, reference, original, diagnosis, body.reply.strip())
    if diagnosis.needs_clarification and target is None:
        target = transfer_question(updated, prompt)
    offer = target if updated.is_correct is True and target else None
    with session_lock:
        if sessions.get(body.session_id) is not state:
            raise HTTPException(409, "The session changed. Try again.")
        if diagnosis.needs_clarification or updated.needs_clarification:
            sessions[body.session_id] = (time.monotonic(), prompt, reference, body.reply.strip(), updated, target, offer)
        else:
            sessions[body.session_id] = (*state[:5], target, offer)
    result = asdict(updated)
    result.pop("raw_model_output", None)
    return {"diagnosis": result, "transfer_question": (
        {"id": offer["id"], "prompt": offer["prompt"]} if offer else None
    )}


@app.post("/api/transfer")
def check_transfer(body: TransferRequest):
    if not body.reply.strip():
        raise HTTPException(422, "Write your reasoning first.")
    with session_lock:
        state = sessions.get(body.session_id)
    if state is None or time.monotonic() - state[0] > 3600:
        raise HTTPException(410, "This diagnosis session expired. Analyze the original answer again.")
    question = state[6]
    if question is None or question["id"] != body.question_id:
        raise HTTPException(409, "Complete the original reasoning check first.")
    # Independent assessment: no original answer, diagnosis, or previous nudge in the prompt.
    diagnosis = model_call(diagnose, question["prompt"], question["correct_answer"], body.reply.strip())
    with session_lock:
        if sessions.get(body.session_id) is not state:
            raise HTTPException(409, "The session changed. Try again.")
    result = asdict(diagnosis)
    result.pop("raw_model_output", None)
    return {"diagnosis": result}


@app.get("/api/health")
def health():
    return {"status": "ok"}


if (DIST / "assets").exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")


@app.get("/")
def index():
    if not (DIST / "index.html").exists():
        raise HTTPException(503, "Build the dashboard first: cd dashboard, npm install, npm run build.")
    return FileResponse(DIST / "index.html")
