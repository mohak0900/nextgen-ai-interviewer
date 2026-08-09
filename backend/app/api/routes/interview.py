import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.schemas.enums import InterviewStatus
from app.core.services.evaluator import evaluate_answer
from app.core.services.interview_manager import InterviewManager
from app.core.services.speech_features import extract_speech_features
from app.core.services.speech_service import synthesize_speech, transcribe_audio
from app.db.database import get_db
from app.db.models import InterviewAnswer, InterviewQuestion, InterviewSession
from app.utils.cleanup import cleanup_session_files, clear_stored_paths
from app.utils.file_parser import ALLOWED_AUDIO_EXTENSIONS, save_upload
from app.utils.logger import get_logger

router = APIRouter(prefix="/interview", tags=["interview"])
logger = get_logger(__name__)
settings = get_settings()


class CreateSessionRequest(BaseModel):
    candidate_name: str | None = None
    company: str
    role: str
    interview_round: str = "technical_1"


class CreateSessionResponse(BaseModel):
    session_id: str
    status: str


@router.post("/sessions", response_model=CreateSessionResponse)
def create_session(req: CreateSessionRequest, db: Session = Depends(get_db)):
    session = InterviewSession(
        id=str(uuid.uuid4()),
        candidate_name=req.candidate_name,
        company=req.company,
        role=req.role,
        interview_round=req.interview_round,
        status=InterviewStatus.CREATED.value,
    )
    db.add(session)
    db.commit()
    return CreateSessionResponse(session_id=session.id, status=session.status)


def _get_session_or_404(db: Session, session_id: str) -> InterviewSession:
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found.")
    return session


@router.post("/sessions/{session_id}/next-question")
async def next_question(session_id: str, db: Session = Depends(get_db)):
    session = _get_session_or_404(db, session_id)

    manager = InterviewManager(db, session)
    if manager.has_reached_limit():
        session.status = InterviewStatus.COMPLETED.value
        db.commit()
        return {"done": True, "message": "Question limit reached for this round."}

    session.status = InterviewStatus.IN_PROGRESS.value
    generated = manager.generate_next_question()

    question_row = InterviewQuestion(
        session_id=session.id,
        sequence_number=len(manager.memory.asked_question_ids) + 1,
        question_text=generated.question,
        category=generated.category.value,
        difficulty=generated.difficulty.value,
        expected_topics=generated.expected_topics,
        source_context_ids=generated.source_context_ids,
    )
    db.add(question_row)
    db.commit()
    db.refresh(question_row)

    audio_path = str(Path(settings.AUDIO_DIR) / f"{question_row.id}.wav")
    try:
        synthesize_speech(generated.question, audio_path)
        question_row.audio_path = audio_path
        db.commit()
    except Exception as e:  
        logger.warning("TTS synthesis failed for question %s: %s", question_row.id, e)

    return {
        "done": False,
        "question_id": question_row.id,
        "question": generated.question,
        "category": generated.category.value,
        "difficulty": generated.difficulty.value,
        "expected_topics": generated.expected_topics,
        "audio_url": f"/api/v1/speech/audio/{question_row.id}" if question_row.audio_path else None,
    }


@router.post("/questions/{question_id}/answer")
async def submit_answer(question_id: str, audio: UploadFile = File(...), db: Session = Depends(get_db)):
    question = db.get(InterviewQuestion, question_id)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found.")

    audio_path = await save_upload(audio, subdir="answers", allowed_extensions=ALLOWED_AUDIO_EXTENSIONS)

    transcription = transcribe_audio(audio_path)
    speech_features = extract_speech_features(transcription.words, transcription.duration_seconds)

    from app.core.schemas.enums import DifficultyLevel, QuestionCategory
    from app.core.schemas.question import GeneratedQuestion

    question_obj = GeneratedQuestion(
        question=question.question_text,
        difficulty=DifficultyLevel(question.difficulty),
        category=QuestionCategory(question.category),
        expected_topics=question.expected_topics or [],
    )

    evaluation = evaluate_answer(
        session_id=question.session_id,
        company=question.session.company,
        role=question.session.role,
        question=question_obj,
        transcript=transcription.text,
        speech=speech_features,
    )

    answer = InterviewAnswer(
        question_id=question.id,
        transcript=transcription.text,
        audio_path=audio_path,
        evaluation_json=evaluation.model_dump(mode="json"),
        overall_answer_score=evaluation.overall_answer_score,
    )
    db.add(answer)
    db.commit()

    print(evaluation.model_dump(mode="json"))
    return {
        "question_id": question.id,
        "transcript": transcription.text,
        "overall_answer_score": evaluation.overall_answer_score,
        "evaluation": evaluation.model_dump(mode="json"),
    }


@router.post("/sessions/{session_id}/end")
def end_session(session_id: str, db: Session = Depends(get_db)):

    session = _get_session_or_404(db, session_id)

    if session.status != InterviewStatus.COMPLETED.value:
        session.status = InterviewStatus.ABANDONED.value

    cleanup_session_files(session)
    clear_stored_paths(session)
    db.commit()

    logger.info("Ended session %s (status=%s)", session_id, session.status)
    return {"session_id": session.id, "status": session.status, "message": "Session ended and temporary files cleaned up."}


@router.get("/sessions/{session_id}")
def get_session(session_id: str, db: Session = Depends(get_db)):
    session = _get_session_or_404(db, session_id)
    return {
        "session_id": session.id,
        "status": session.status,
        "company": session.company,
        "role": session.role,
        "interview_round": session.interview_round,
        "questions_asked": len(session.questions),
    }
