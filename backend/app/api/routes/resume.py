from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.langchain_pipeline.loaders import load_resume
from app.core.langchain_pipeline.splitter import split_documents
from app.core.langchain_pipeline.vectorstore import index_documents, resume_store
from app.db.database import get_db
from app.db.models import InterviewSession
from app.utils.file_parser import ALLOWED_DOC_EXTENSIONS, save_upload
from app.utils.logger import get_logger

router = APIRouter(prefix="/resume", tags=["resume"])
logger = get_logger(__name__)


@router.post("/{session_id}/upload")
async def upload_resume(
    session_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(
            status_code=404,
            detail="Interview session not found.",
        )

    path = await save_upload(
        file,
        subdir="resumes",
        allowed_extensions=ALLOWED_DOC_EXTENSIONS,
    )

    docs = load_resume(path)
    chunks = split_documents(docs)
    chunk_ids = index_documents(
        resume_store(),
        chunks,
        session_id=session_id,
    )

    session.resume_path = path
    db.commit()

    logger.info(
        "Indexed %d resume chunks for session %s",
        len(chunk_ids),
        session_id,
    )

    return {
        "session_id": session_id,
        "resume_path": path,
        "chunks_indexed": len(chunk_ids),
    }