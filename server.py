from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from transcript import get_transcript_text
from tuttor import ask_tutor
from quiz import generate_quiz

app = FastAPI(title="YouTube AI Tutor")

# Allow requests from a local web UI or Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    video_url: str
    question: str
    current_time: float | None = None
    history: list[dict] = []


class QuizRequest(BaseModel):
    video_url: str
    current_time: float | None = None
    num_questions: int = 3


@app.post("/ask")
def ask_endpoint(req: AskRequest):
    """Answer a question about the video up to current_time, or the whole video if None."""
    try:
        transcript_text = get_transcript_text(req.video_url, max_seconds=req.current_time)
        up_to_now = req.current_time is not None
        answer = ask_tutor(
            transcript_text,
            req.question,
            history=req.history,
            up_to_current_time=up_to_now,
        )
        return {"answer": answer}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/quiz")
def quiz_endpoint(req: QuizRequest):
    """Generate multiple-choice comprehension questions from the video transcript."""
    try:
        transcript_text = get_transcript_text(req.video_url, max_seconds=req.current_time)
        questions = generate_quiz(transcript_text, num_question=req.num_questions)
        return {"questions": questions}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
