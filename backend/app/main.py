"""FastAPI entry point."""

import threading
from contextlib import asynccontextmanager
from dataclasses import asdict

from fastapi import FastAPI, Form, HTTPException, Response, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from . import llm
from .attempts import router as attempts_router
from .background import router as background_router
from .db import get_connection, init_db
from .evaluate import Feedback, SpeakingFeedback, evaluate, evaluate_speaking
from .follow_up import generate_follow_up
from .llm import LLMError
from .models import router as models_router
from .other_apps import router as other_apps_router
from .paths import FRONTEND_DIST
from .settings import router as settings_router
from .speech import synthesize
from .transcribe import caption, to_wav, transcribe
from .version import router as version_router

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    # LiteLLM takes seconds to load; the app opens without waiting for it.
    threading.Thread(target=llm.load, daemon=True).start()
    yield


app = FastAPI(title="sos-my-interview", lifespan=lifespan)
app.include_router(attempts_router)
app.include_router(background_router)
app.include_router(models_router)
app.include_router(other_apps_router)
app.include_router(settings_router)
app.include_router(version_router)


class Question(BaseModel):
    id: int
    category: str
    text: str
    # The job posting a tailored question was written for; None for common questions.
    posting_id: int | None


class Turn(BaseModel):
    question: str = Field(min_length=1)
    answer: str = Field(min_length=1)


class FollowUpRequest(BaseModel):
    turns: list[Turn] = Field(min_length=1)
    # The saved question being answered; selects the job posting used as context.
    question_id: int | None = None


class FollowUpResponse(BaseModel):
    question: str


class TranscriptResponse(BaseModel):
    text: str
    clarity: int | None
    unclear_words: list[str]
    words_per_minute: int | None


class CaptionResponse(BaseModel):
    text: str


class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=2000)


class EvaluateRequest(BaseModel):
    turns: list[Turn] = Field(min_length=1)
    question_id: int | None = None


@app.get("/api/health")
def health() -> dict[str, str]:
    """Lets the desktop shell know the server is ready."""
    return {"status": "ok"}


@app.get("/api/questions", response_model=list[Question])
def list_questions() -> list[Question]:
    """Common questions plus the tailored questions of every job posting."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, category, text, posting_id FROM questions"
            " WHERE category != 'archived' ORDER BY id"
        ).fetchall()
    return [Question(**dict(row)) for row in rows]


@app.post("/api/follow-up", response_model=FollowUpResponse)
def follow_up(body: FollowUpRequest) -> FollowUpResponse:
    try:
        question = generate_follow_up([(t.question, t.answer) for t in body.turns], body.question_id)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
    return FollowUpResponse(question=question)


@app.post("/api/transcribe", response_model=TranscriptResponse)
def transcribe_answer(file: UploadFile) -> TranscriptResponse:
    try:
        result = transcribe(file.file)
    except Exception as e:
        # Undecodable upload or a failed model download/load; report it to the UI.
        raise HTTPException(status_code=502, detail=f"Transcription failed: {e}") from e
    return TranscriptResponse(**asdict(result))


@app.post("/api/captions", response_model=CaptionResponse)
def caption_chunk(file: UploadFile) -> CaptionResponse:
    """Quick transcript of a few seconds of speech, for live captions while recording."""
    try:
        return CaptionResponse(text=caption(file.file))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Captioning failed: {e}") from e


@app.post("/api/evaluate", response_model=Feedback)
def evaluate_answers(body: EvaluateRequest) -> Feedback:
    try:
        return evaluate([(t.question, t.answer) for t in body.turns], body.question_id)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e


@app.post("/api/evaluate/speaking", response_model=SpeakingFeedback)
def evaluate_speaking_answers(
    files: list[UploadFile],
    questions: list[str] = Form(),
    transcripts: list[str] = Form(),
) -> SpeakingFeedback:
    """Score how the answers sound. Each file pairs with the question/transcript at its index."""
    if not (len(files) == len(questions) == len(transcripts)):
        raise HTTPException(status_code=422, detail="files, questions, and transcripts must align.")
    try:
        clips = [
            (question, transcript, to_wav(file.file))
            for file, question, transcript in zip(files, questions, transcripts)
        ]
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Could not read the audio: {e}") from e
    try:
        return evaluate_speaking(clips)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e


@app.post("/api/speech")
def speech(body: SpeechRequest) -> Response:
    try:
        audio = synthesize(body.text)
    except Exception as e:
        # Model still downloading, failed to load, or synthesis failed; the UI falls back to the browser voice.
        raise HTTPException(status_code=502, detail=f"Speech synthesis failed: {e}") from e
    return Response(content=audio, media_type="audio/wav")


@app.get("/{path:path}", include_in_schema=False)
def frontend(path: str) -> FileResponse:
    """Serve the built frontend, so the whole app runs from this one server."""
    index = FRONTEND_DIST / "index.html"
    if path.startswith("api/") or not index.is_file():
        raise HTTPException(status_code=404, detail="Not found")
    file = (FRONTEND_DIST / path).resolve()
    if file.is_file() and file.is_relative_to(FRONTEND_DIST.resolve()):
        return FileResponse(file)
    # Any other path is a client-side route; the Vue router takes it from here.
    return FileResponse(index)
