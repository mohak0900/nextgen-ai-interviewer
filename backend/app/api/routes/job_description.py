from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.langchain_pipeline.loaders import load_document, load_job_description
from app.core.langchain_pipeline.splitter import split_documents
from app.core.langchain_pipeline.vectorstore import index_company_knowledge, index_documents, jd_store
from app.db.database import get_db
from app.db.models import InterviewSession
from app.utils.file_parser import ALLOWED_DOC_EXTENSIONS, save_upload
from app.utils.logger import get_logger

router = APIRouter(tags=["job_description"])
logger = get_logger(__name__)


@router.post("/job-description/{session_id}/upload")
async def upload_job_description(
    session_id: str,
    file: UploadFile | None = File(None),
    text: str | None = Form(None),
    db: Session = Depends(get_db),
):
    session = db.get(InterviewSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found.")
    if not file and not text:
        raise HTTPException(status_code=400, detail="Provide either a JD file or raw JD text.")

    path = None
    if file:
        path = await save_upload(file, subdir="job_descriptions", allowed_extensions=ALLOWED_DOC_EXTENSIONS)

    docs = load_job_description(path=path, raw_text=text)
    chunks = split_documents(docs)
    chunk_ids = index_documents(jd_store(), chunks, session_id=session_id)

    session.jd_path = path
    db.commit()

    logger.info("Indexed %d JD chunks for session %s", len(chunk_ids), session_id)
    return {"session_id": session_id, "jd_path": path, "chunks_indexed": len(chunk_ids)}

