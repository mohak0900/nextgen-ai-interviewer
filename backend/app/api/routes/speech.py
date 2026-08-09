from pathlib import Path

from starlette.background import BackgroundTask

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.services.speech_features import extract_speech_features
from app.core.services.speech_service import synthesize_speech, transcribe_audio
from app.db.database import get_db
from app.db.models import InterviewQuestion
from app.utils.file_parser import ALLOWED_AUDIO_EXTENSIONS, save_upload

router = APIRouter(prefix="/speech", tags=["speech"])
settings = get_settings()


@router.get("/audio/{question_id}")
def get_question_audio(question_id: str, db: Session = Depends(get_db)):
    question = db.get(InterviewQuestion, question_id)
    if not question or not question.audio_path or not Path(question.audio_path).exists():
        raise HTTPException(status_code=404, detail="Audio not found for this question.")

    return FileResponse(question.audio_path, media_type="audio/wav")


class TTSRequest(BaseModel):
    text: str


def _delete_quietly(path: str) -> None:
    try:
        Path(path).unlink(missing_ok=True)
    except Exception:
        pass


@router.post("/tts")
async def text_to_speech(req: TTSRequest):
    
    import uuid

    out_path = str(Path(settings.AUDIO_DIR) / "adhoc" / f"{uuid.uuid4()}.wav")
    synthesize_speech(req.text, out_path)
    return FileResponse(out_path, media_type="audio/wav", background=BackgroundTask(_delete_quietly, out_path))
    

@router.post("/stt")
async def speech_to_text(audio: UploadFile = File(...)):
    
    audio_path = await save_upload(audio, subdir="adhoc", allowed_extensions=ALLOWED_AUDIO_EXTENSIONS)
    try:
        result = transcribe_audio(audio_path)
        features = extract_speech_features(result.words, result.duration_seconds)
    finally:
        _delete_quietly(audio_path)
    return {
        "transcript": result.text,
        "duration_seconds": result.duration_seconds,
        "speech_features": features.__dict__,
    }
