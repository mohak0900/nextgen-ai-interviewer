
from pathlib import Path

from app.config import get_settings
from app.core.langchain_pipeline.vectorstore import clear_session
from app.db.models import InterviewSession
from app.utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)


def _delete_file(path: str | None) -> None:
    if not path:
        return
    try:
        p = Path(path)
        if p.exists():
            p.unlink()
    except Exception as e:  
        logger.warning("Failed to delete file %s: %s", path, e)


def _remove_if_empty(path: Path) -> None:
    try:
        if path.exists() and path.is_dir() and not any(path.iterdir()):
            path.rmdir()
    except Exception:
        pass


def cleanup_session_files(session: InterviewSession) -> None:
    
    _delete_file(session.resume_path)
    _delete_file(session.jd_path)

    for question in session.questions:
        _delete_file(question.audio_path)
        if question.answer:
            _delete_file(question.answer.audio_path)

    for subdir in ("resumes", "job_descriptions", "answers"):
        _remove_if_empty(Path(settings.UPLOAD_DIR) / subdir)
    _remove_if_empty(Path(settings.AUDIO_DIR))

    try:
        clear_session(session.id)
    except Exception as e:
        logger.warning("Failed to clear vector store for session %s: %s", session.id, e)


def clear_stored_paths(session: InterviewSession) -> None:
    
    session.resume_path = None
    session.jd_path = None
    for question in session.questions:
        question.audio_path = None
        if question.answer:
            question.answer.audio_path = None
